from ..interfaces.base_observer                       import BaseObserver
from common.dto.auth_request                          import AuthRequest
from common.dto.registration_request                  import RegistrationRequest
from common.dto.message_request                       import MessageRequest
from common.models.message_model                      import MessageModel
from ..network.tcp_server                             import TcpServer
from ..repository.base_server_message_repository      import BaseMessageRepository
from datetime                                         import datetime
from argon2                                           import PasswordHasher
from argon2.exceptions                                import VerifyMismatchError
import json


class ChatManager(BaseObserver):
    """Наблюдение за выполнением операций в TCP сервере(Разделение ответственности)"""
    def __init__(self, tcp_server: TcpServer, db: BaseMessageRepository) -> None:
        self.server = tcp_server
        self.hasher = PasswordHasher()
        self.senders: dict[tuple[str, int], int] = {}
        self.recipient: dict[int, tuple[str, int]] = {}
        self.defferent_answer: dict[int, list[bytes]] = {}
        self.db = db

    async def on_message_received(self, client_id: tuple[str, int], message: bytes) -> None:
        """ Получаем сообщение из байт -> json. если статуса нет -> выкидываем; если статус auth -> делаем свою модель данных AuthRequest, 
        запоминаем отправителя и получателя; формируем ответ(байты) и отправляем клиенту; если статус send_message -> проверяем что такой
        клиент зарегистрирован, создаём модель MessageRequest из неё формируем ответ сервера через MessageModel и через client_write 
        отправляем получателю."""
        try:
            json_message: dict = json.loads(message)
            if json_message.get('status', None) is None:
                print(f'Неверный формат ответа')
                return None
            elif json_message.get('status', None) == 'reg':
                await self.registration_status(json_message, client_id)
            elif json_message.get('status', None) == 'auth': 
                await self.auth_status(json_message, client_id)
            elif json_message.get('status') == 'send_message':
                await self.send_message_status(json_message, client_id)
            elif json_message.get('status', None) == 'get_public_key':
                await self.get_public_key_status(json_message, client_id)
            elif json_message.get('status', None) == 'delete_message':
                await self.delete_message_status(json_message, client_id)
            elif json_message.get('status', None) == 'edit_message':
                await self.edit_message_status(json_message, client_id)
            elif json_message.get('status', None) == 'found_user':
                await self.found_user_status(json_message, client_id)
            elif json_message.get('status', None) == 'restore_delete_message':
                await self.restore_delete_message(json_message, client_id)
            elif json_message.get('status', None) == 'restore_edit_message':
                await self.restore_edit_status(json_message, client_id)
        except Exception as e:
            print(f'Ошибка обработки ответа: {e}')
            return None
        
    async def registration_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        request = RegistrationRequest.from_dict(json_message)
        if request is not None:
            _user_id = self.db.add_new_user(request.user, request.email, request.public_key, self.hasher.hash(request.password))
            if _user_id is not None:
                self.senders[client_id] = _user_id
                self.recipient[_user_id] = client_id
                server_req = (json.dumps({f'status': 'reg_success', 'user_id':  _user_id}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
            else:
                server_req = (json.dumps({f'status': 'mistake_on_create_user'}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
        else:
            server_req = (json.dumps({f'status': 'invalid_reg_request_format'}) + '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)

    async def auth_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        request = AuthRequest.from_dict(json_message)
        if request is not None:
            user = self.db.check_user(request.email)
            if user is not None:
                    try: 
                        self.hasher.verify(user.hash_password, request.password)
                        if user.id in list(self.senders.values()):
                            key = [key for key, values in self.senders.items() if values == user.id]
                            if len(key) > 0:
                                del self.senders[key[0]]
                        self.senders[client_id] = user.id
                        self.recipient[user.id] = client_id
                        server_req = (json.dumps({f'status': 'auth_success', 'user_id': user.id}) + '\n').encode('utf-8')
                        await self.server.client_write(client_id, server_req)
                        if user.id in self.defferent_answer:
                            for message in self.defferent_answer[user.id]:
                                await self.server.client_write(client_id, message)
                            del self.defferent_answer[user.id]
                                
                    except VerifyMismatchError as e:
                        print(f'Ошибка сверки паролей: {e}')
                        server_req = (json.dumps({f'status': 'mistake_on_password'}) + '\n').encode('utf-8')
                        await self.server.client_write(client_id, server_req)
            else:
                server_req = (json.dumps({f'status': 'no_such_user_auth'}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
        else:
            server_req = (json.dumps({f'status': 'invalid_auth_request_format'}) + '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)

    async def send_message_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        if client_id not in self.senders:
            print('Такого пользователя нет!')
            return None
        mes_req =  MessageRequest.from_dict(json_message) 
        if mes_req is not None:
            if self.db.found_user(mes_req.recipient_id) != None:
                client_message = MessageModel(mes_req.uuid, mes_req.message, datetime.now(), self.senders.get(client_id), mes_req.sender_name, 
                                                mes_req.recipient_id, mes_req.encryption, mes_req.encryption_key)
                server_req = (json.dumps(client_message.to_dict()) + '\n').encode('utf-8')
                self.db.save_history(client_message)
                if mes_req.recipient_id not in self.recipient:
                    if mes_req.recipient_id not in self.defferent_answer:
                        self.defferent_answer[mes_req.recipient_id] = [server_req]
                    else:
                        self.defferent_answer[mes_req.recipient_id].append(server_req)
                else:
                    await self.server.client_write(self.recipient.get(mes_req.recipient_id), server_req)
            else:
                server_req = (json.dumps({f'status': 'no_such_user_mes', 'uuid': mes_req.uuid}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
        else:
            print('Ошибка при сборе MessageRequest')
            return None

    async def get_public_key_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        user_public_key = self.db.get_public_key(json_message['recipient'])
        if user_public_key is None:
            server_req = (json.dumps({f'status': 'no_public_key', 'recipient': json_message['recipient']}) +  '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)
            return None
        else:
            server_req = (json.dumps({f'status': 'return_public_key', 'public_key': user_public_key,
                                        'recipient': json_message['recipient']}) +  '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)

    async def delete_message_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        if json_message.get('uuid', None) != None and json_message.get('id_attempt', None) != None:
            if client_id in self.senders:
                author_id = self.db.check_message_user(json_message['uuid'])
                if author_id is not None:
                    if author_id == self.senders[client_id]:
                        db_answer = self.db.delete_message(json_message.get('uuid', None))
                        if db_answer is not None:
                            server_req =  (json.dumps({f'status': 'delete_message', 'uuid': json_message['uuid'], 
                                                       'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                            await self.server.client_write(client_id, server_req)
                            if db_answer.recipient in self.recipient:
                                await self.server.client_write(self.recipient[db_answer.recipient], server_req)
                            elif db_answer.recipient in self.defferent_answer:
                                self.defferent_answer[db_answer.recipient].append(server_req)
                            elif db_answer.recipient not in self.defferent_answer:
                                self.defferent_answer[db_answer.recipient] = [server_req]
                        else:
                            server_req = (json.dumps({f'status': 'mistake_on_delete_message',
                                                      'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                            await self.server.client_write(client_id, server_req)
                    else:
                        server_req = (json.dumps({f'status': 'no_rights_delete', 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                        await self.server.client_write(client_id, server_req)
                else:
                    server_req = (json.dumps({f'status': 'no_such_message_delete', 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                    await self.server.client_write(client_id, server_req)    
            else:
                server_req = (json.dumps({f'status': 'login_wasnt_successful_delete', 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)    
        else:
            server_req = (json.dumps({f'status': 'invalid_delete_request_format'}) + '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)
                            
    async def edit_message_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
            if json_message.get('uuid', None) != None and json_message.get('message', None) != None and json_message.get('encryption', None) != None \
                    and (json_message.get('encryption', None) == "Без шифрования" or json_message.get('encryption_key', None) != None) \
                            and json_message['id_attempt'] != None:
                if client_id in self.senders:
                    author_id = self.db.check_message_user(json_message['uuid'])
                    if author_id is not None:
                        if author_id == self.senders[client_id]:
                            db_answer = self.db.edit_message(json_message.get('uuid', None), json_message.get('message'),  json_message.get('encryption'),
                                                             json_message.get('encryption_key'))
                            if db_answer is not None:
                                server_req =  (json.dumps({f'status': 'edit_message', 'uuid': json_message['uuid'], 'message': 
                                        json_message.get('message'), 'sender': db_answer[0].sender, 'encryption': json_message['encryption'], 
                                        'encryption_key': json_message['encryption_key'], 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                                await self.server.client_write(client_id, server_req)
                                if db_answer[1].recipient in self.recipient:
                                    await self.server.client_write(self.recipient[db_answer[1].recipient], server_req)
                                elif db_answer[1].recipient in self.defferent_answer:
                                   self.defferent_answer[db_answer[1].recipient].append(server_req)
                                elif db_answer[1].recipient not in self.defferent_answer:
                                    self.defferent_answer[db_answer[1].recipient] = [server_req]
                            else:
                                server_req = (json.dumps({f'status': 'mistake_on_edit_message', 
                                                          'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                                await self.server.client_write(client_id, server_req) 
                        else:
                            server_req = (json.dumps({f'status': 'no_rights_edit', 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                            await self.server.client_write(client_id, server_req)   
                    else:
                        server_req = (json.dumps({f'status': 'no_such_message_edit', 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                        await self.server.client_write(client_id, server_req)    
                else:
                    server_req = (json.dumps({f'status': 'login_wasnt_successful_edit', 'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                    await self.server.client_write(client_id, server_req)    
            else:
                server_req = (json.dumps({f'status': 'invalid_edit_request_format'}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)

    async def found_user_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        if json_message.get('id') != None:
            user = self.db.found_user(json_message.get('id'))
            if user != None:
                server_req = (json.dumps({f'status': 'take_user_name', 'name': user.user, 'id': user.id}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
            else:
                server_req = (json.dumps({f'status': 'user_not_founded'}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
        else:
            return None

    async def restore_delete_message(self, json_message: dict, client_id: tuple[str, int]) -> None:
        if json_message.get('uuid', None) != None and json_message.get('id_attempt', None) != None:
            if client_id in self.senders:
                author_id = self.db.check_message_user(json_message['uuid'])
                if author_id is not None:
                    if author_id == self.senders[client_id]:
                        db_answer = self.db.restore_message(json_message.get('uuid'))
                        if db_answer != None:
                            server_req = (json.dumps({f'status': 'restored_delete_message', 'message': db_answer.to_dict(), 
                                                      'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                            await self.server.client_write(client_id, server_req)
                            if db_answer.recipient in self.recipient:
                                await self.server.client_write(self.recipient[db_answer.recipient], server_req)
                            elif db_answer.recipient in self.defferent_answer:
                                self.defferent_answer[db_answer.recipient].append(server_req)
                            elif db_answer.recipient not in self.defferent_answer:
                                self.defferent_answer[db_answer.recipient] = [server_req]
                        else:
                            server_req = (json.dumps({f'status': 'mistake_on_restore_delete_message', 'uuid': json_message.get('uuid'),
                                                      'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                            await self.server.client_write(client_id, server_req)
                    else:
                        server_req = (json.dumps({f'status': 'no_rights_restore_delete', 'uuid': json_message.get('uuid'),
                                                  'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                        await self.server.client_write(client_id, server_req) 
                else:
                    server_req = (json.dumps({f'status': 'no_such_message_restore_delete', 'uuid': json_message.get('uuid'),
                                              'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                    await self.server.client_write(client_id, server_req)    
            else:
                server_req = (json.dumps({f'status': 'login_wasnt_successful_restore_delete', 'uuid': json_message.get('uuid'),
                                          'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                await self.server.client_write(client_id, server_req)
        else:
            server_req = (json.dumps({f'status': 'invalid_restore_request_format_delete', 'uuid': json_message.get('uuid')}) + '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)

    async def restore_edit_status(self, json_message: dict, client_id: tuple[str, int]) -> None:
        if json_message.get('uuid', None) != None and json_message.get('message', None) != None and json_message.get('encryption', None) != None and\
                (json_message.get('encryption', None) == "Без шифрования" or json_message.get('encryption_key', None) != None) \
                        and json_message['id_attempt'] != None:
                if client_id in self.senders:
                    author_id = self.db.check_message_user(json_message['uuid'])
                    if author_id is not None:
                        if author_id == self.senders[client_id]:
                            db_answer = self.db.edit_message(json_message.get('uuid'), json_message.get('message'), json_message.get('encryption'), 
                                                            json_message.get('encryption_key'))
                            if db_answer != None:
                                server_req = (json.dumps({f'status': 'restored_edit_message', 'message': db_answer[1].to_dict(),
                                                          'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                                await self.server.client_write(client_id, server_req)
                                if db_answer[1].recipient in self.recipient:
                                    await self.server.client_write(self.recipient[db_answer[1].recipient], server_req)
                                elif db_answer[1].recipient in self.defferent_answer:
                                    self.defferent_answer[db_answer[1].recipient].append(server_req)
                                elif db_answer[1].recipient not in self.defferent_answer:
                                    self.defferent_answer[db_answer[1].recipient] = [server_req]
                            else:
                                server_req = (json.dumps({f'status': 'mistake_on_restore_edit_message', 'uuid': json_message.get('uuid'),
                                                          'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                                await self.server.client_write(client_id, server_req)
                        else:
                            server_req = (json.dumps({f'status': 'no_rights_restore_edit', 'uuid': json_message.get('uuid'),
                                                      'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                            await self.server.client_write(client_id, server_req) 
                    else:
                        server_req = (json.dumps({f'status': 'no_such_message_restore_edit', 'uuid': json_message.get('uuid'),
                        'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                        await self.server.client_write(client_id, server_req)
                else:
                    server_req = (json.dumps({f'status': 'login_wasnt_successful_restore_edit', 'uuid': json_message.get('uuid'),
                                              'id_attempt': json_message['id_attempt']}) + '\n').encode('utf-8')
                    await self.server.client_write(client_id, server_req)
        else:
            server_req = (json.dumps({f'status': 'invalid_restore_request_format_edit', 'uuid': json_message.get('uuid')}) + '\n').encode('utf-8')
            await self.server.client_write(client_id, server_req)
            

    async def on_client_disconnected(self, client_id: tuple[str, int]) -> bool:
        delete_id: int = self.senders.pop(client_id, None)
        if delete_id is None:
            return False
        elif self.recipient.pop(delete_id, None) is not None:
            return True
        else:
            return False

    async def on_client_connected(self, client_id: tuple[str, int]) -> None:
        print(f'Новое подключение! Клиент: {client_id}')

    async def get_history(self, id_senders: int, id_recipient: int) -> list[MessageModel] | None:
        return self.db.get_history(id_senders, id_recipient)