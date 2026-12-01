from PyQt6.QtCore                                       import pyqtSignal, QObject
from ..services.base_client_service                     import BaseClientService
from common.models.message_model                        import MessageModel
from ..repositories.base_client_message_repository      import BaseClientMessageRepository
from ..encryption.encryption_factory                    import EncryptionFactory
from ..encryption.base_encryption                       import BaseEncryption
from datetime                                           import datetime
from Cryptodome.Cipher                                  import PKCS1_OAEP
from Cryptodome.PublicKey                               import RSA
from ..commands.local_command_manager                   import LocalCommandManager
from ..commands.local_edit_command                      import LocalEditCommand
from ..commands.local_delete_command                    import LocalDeleteCommand
from common.dto.reg_auth_result                         import RegAuthResult
from common.dto.public_key_result                       import PublicKeyResult
from common.dto.restore_result                          import RestoreResult
from common.dto.delete_result                           import DeleteResult
from common.dto.message_result                          import MessageResult
from common.dto.found_user_result                       import FoundUserResult
from common.dto.edit_message_result                     import EditMessageResult
from client.viewmodel.action_model                      import ActionModel
from uuid                                               import uuid4
import base64


class ClientViewModel(QObject):
    connect_sign = pyqtSignal(bool)
    authorized = pyqtSignal(object)
    registered = pyqtSignal(object)
    public_key = pyqtSignal(object)
    founded_user = pyqtSignal(object)
    user_chats = pyqtSignal(object)
    sended_message = pyqtSignal(object)
    message = pyqtSignal(object)
    block_send_message = pyqtSignal(bool)
    recipient_not_ready = pyqtSignal(bool)
    local_deleted_message = pyqtSignal(str)
    local_edited_message = pyqtSignal(str)
    local_undo_deleted_message = pyqtSignal(str)
    local_undo_edited_message = pyqtSignal(str)
    server_deleted_message = pyqtSignal(object)
    server_undo_deleted_message = pyqtSignal(object)
    server_edited_message = pyqtSignal(object)
    server_undo_edited_message = pyqtSignal(object)
    def __init__(self, client_service: BaseClientService, db: BaseClientMessageRepository) -> None:
        super().__init__()
        self.client_service = client_service
        self.client_service.connection.connect(self._get_connection_res)
        self.client_service.registr.connect(self._get_registration_res)
        self.client_service.authorization.connect(self._get_authorization_res)
        self.client_service.key.connect(self._on_public_key_received)
        self.client_service.deleted.connect(self.server_delete_message)
        self.client_service.restore_delete.connect(self.server_undo_delete_message)
        self.client_service.founded_user.connect(self.get_user_name)
        self.client_service.message.connect(self._on_message_received)
        self.client_service.edited.connect(self.server_edit_message)
        self.client_service.restore_edit.connect(self.server_undo_edit_message)
        self.db = db
        self.recipients_public_key: dict[int, str] = {}
        self.users_name: dict[int, str] = {}
        self.command = LocalCommandManager()
        self.server_actions: dict[str, ActionModel] = {}
        self._undo_expected_operation = None
        self._redo_expected_operation = None
        
    def connect(self, host: str, port: int) -> None:
        self.client_service.connect(host, port)

    def _get_connection_res(self, sig: bool) -> None:
        self.connect_sign.emit(sig)

    def authorization(self, email: str, password: str) -> None:
        self.client_service.authorize(email, password)

    def _get_authorization_res(self, model: RegAuthResult) -> None:
        if model.success:
            self.my_id = model.user_id
            self.client_service.found_user(self.my_id)
            self.authorized.emit(RegAuthResult(model.success, model.user_id, model.error))
        elif not model.success and model.error == 'mistake_on_password':
            self.authorized.emit(RegAuthResult(model.success, model.user_id, 'Ошибка в пароле'))
        elif not model.success and model.error == 'no_such_user_auth':
            self.authorized.emit(RegAuthResult(model.success, model.user_id, 'Пользователь не зарегистрирован'))
        elif not model.success and model.error == 'invalid_auth_request_format':
            self.authorized.emit(RegAuthResult(model.success, model.user_id, 'Ошибка при заполнении'))

    def registration(self, name: str, email: str, password: str) -> None:
        self.client_service.registrate(name, email, password)

    def _get_registration_res(self, model: RegAuthResult) -> None:
        if model.success:
            self.my_id = model.user_id
            self.registered.emit(RegAuthResult(model.success, model.user_id, model.error))
        elif not model.success and model.error == 'mistake_on_create_user':
            self.registered.emit(RegAuthResult(model.success, model.user_id, 'Ошибка при создании пользователя'))
        elif not model.success and model.error == 'invalid_reg_request_format':
            self.registered.emit(RegAuthResult(model.success, model.user_id, 'Ошибка при заполнении'))

    def get_history(self, id_senders: int, id_recipient: int) -> list[MessageModel] | None:
        return self.db.get_history(id_senders, id_recipient)

    def get_public_key(self, id_recipient: int) -> None:
        self.client_service.request_public_key(id_recipient)

    def _on_public_key_received(self, model: PublicKeyResult) -> None:
        if model.success:
            self.recipients_public_key[model.recipient] = model.public_key
        elif not model.success and model.error == 'no_public_key':
            self.public_key.emit(PublicKeyResult(model.success, model.public_key, model.recipient, 'Пользователь не зарегистирован'))

    def send_message(self, message: str, recipient_id: int, encryption: str) -> None:
        time = datetime.now()
        if self.users_name.get(self.my_id, None) != None:
            if encryption != "Без шифрования":
                if self.recipients_public_key.get(recipient_id, None) != None:
                        uuid = str(uuid4())
                        rsa = RSA.importKey(self.recipients_public_key[recipient_id])
                        cipher_rsa = PKCS1_OAEP.new(rsa) 
                        enc = EncryptionFactory.get_class(encryption)
                        enc.generate_key()
                        secret_key = base64.b64encode(cipher_rsa.encrypt(enc.key)).decode('utf-8')
                        mes = MessageModel(uuid, message, time, self.my_id, self.users_name.get(self.my_id), 
                                            recipient_id, encryption, secret_key)
                        self.db.save_message(mes)
                        self.sended_message.emit(mes)
                        self.client_service.send_message(uuid, enc.encryption(message), recipient_id, self.users_name.get(self.my_id), 
                                                encryption, secret_key)
                else:
                    self.recipient_not_ready.emit(True)
            else:
                uuid = str(uuid4())
                mes = MessageModel(uuid, message, time, self.my_id, self.users_name.get(self.my_id), recipient_id, encryption, None)
                self.db.save_message(mes)
                self.sended_message.emit(mes)
                self.client_service.send_message(uuid, message, recipient_id, self.users_name.get(self.my_id), None, None)
        else:
            self.block_send_message.emit(True)

    def find_user(self, user_id: int) -> None:
        self.client_service.found_user(user_id)

    def get_user_name(self, sig: FoundUserResult) -> None:
        if sig.error:
            self.founded_user.emit(sig)
        else:
            self.users_name[sig.id] = sig.name
            self.founded_user.emit(sig)

    def get_user_chat(self, sender_id: int) -> dict[int, str | None] | None:
        chats = self.db.get_user_chats(sender_id)
        return chats

    def _on_message_received(self, sig: MessageModel | MessageResult) -> None:
        if isinstance(sig, MessageModel):
            if sig.encryption != None and sig.encryption_key != None: 
                pem = self.db.get_keys()[0]
                rsa_key = RSA.import_key(pem)
                cipher_rsa = PKCS1_OAEP.new(rsa_key)
                enc_key = base64.b64decode(sig.encryption_key)
                enc_key_str = cipher_rsa.decrypt(enc_key).decode('utf-8')
                fernet: BaseEncryption = EncryptionFactory.get_class(sig.encryption)
                fernet.key = enc_key_str
                new_message = fernet.decryption(sig.message)
                sig.message = new_message
                self.db.save_message(sig)
                self.message.emit(sig)
            else:
                self.db.save_message(sig)
                self.message.emit(sig)
        elif isinstance(sig, MessageResult):
            self.db.delete_message(sig.uuid)
            self.message.emit(sig)

    def user_delete_message(self, uuid: str) -> None:
        if self._undo_expected_operation is None and self._redo_expected_operation is None:
            deleter = LocalDeleteCommand(uuid, self.db)
            deleter.delete.connect(self.local_delete_message)
            deleter.unded.connect(self.local_undo_delete_message)
            if self.command.execute(deleter):
                id_attempt = str(uuid4())
                self.client_service.send_delete_message(uuid, id_attempt)
                self.server_actions[id_attempt] = ActionModel("undo", deleter)

    def local_delete_message(self, sig: MessageModel) -> None:
        self.local_deleted_message.emit(sig.uuid)

    def local_undo_delete_message(self, sig: MessageModel) -> None:
        self.local_undo_deleted_message.emit(sig.uuid)

    def server_delete_message(self, res: DeleteResult) -> None:
        if not res.success:
            com: ActionModel = self.server_actions[res.id_attempt]
            self.command.undo_current_command(com.object)
            del self.server_actions[res.id_attempt]
        elif res.id_attempt not in self.server_actions:
            self.db.delete_message(res.uuid)
            self.server_deleted_message.emit(res)
        else:
            del self.server_actions[res.id_attempt]
        if res.id_attempt == self._redo_expected_operation:
            self._redo_expected_operation = None
  
    def server_undo_delete_message(self, res: RestoreResult) -> None:
        if not res.success:
            com: ActionModel = self.server_actions[res.id_attempt]
            self.command.execute_current_command(com.object)
            del self.server_actions[res.id_attempt]
        elif res.id_attempt not in self.server_actions:
            if res.message.encryption != None and res.message.encryption_key != None: 
                pem = self.db.get_keys()[0]
                rsa_key = RSA.import_key(pem)
                cipher_rsa = PKCS1_OAEP.new(rsa_key)
                enc_key = base64.b64decode(res.message.encryption_key)
                enc_key_str = cipher_rsa.decrypt(enc_key).decode('utf-8')
                fernet: BaseEncryption = EncryptionFactory.get_class(res.message.encryption)
                fernet.key = enc_key_str
                new_message = fernet.decryption(res.message.message)
                res.message.message = new_message
            self.db.save_message(res.message)
            self.server_undo_deleted_message.emit(res)
        else:
            del self.server_actions[res.id_attempt]
        if self._undo_expected_operation == res.id_attempt:
            self._undo_expected_operation = None

    def user_edit_message(self, uuid: str,  message: str) -> None:
        if self._undo_expected_operation is None and self._redo_expected_operation is None:
            editer = LocalEditCommand(uuid, self.db, message)
            editer.edit_message.connect(self.local_edit_message)
            editer.unded.connect(self.local_undo_edit_message)
            id_attempt = str(uuid4())
            if self.command.execute(editer):
                if editer.new_message.encryption != "Без шифрования":
                    rsa_key = RSA.import_key(self.recipients_public_key[editer.new_message.recipient])
                    fernet: BaseEncryption = EncryptionFactory.get_class(editer.new_message.encryption)
                    fernet.generate_key()
                    new_message = fernet.encryption(editer.new_message.message)
                    cipher_rsa = PKCS1_OAEP.new(rsa_key)
                    enc_key = base64.b64encode(cipher_rsa.encrypt(fernet.key))
                    enc_key_str = enc_key.decode('utf-8')
                    self.client_service.send_edit_message(editer.new_message.uuid, new_message, 
                                                        editer.new_message.encryption, enc_key_str, id_attempt)
                else:
                    self.client_service.send_edit_message(editer.new_message.uuid, editer.new_message.message, 
                                                        editer.new_message.encryption, editer.new_message.encryption_key, 
                                                        id_attempt)
                self.server_actions[id_attempt] = ActionModel("undo", editer)

    def local_edit_message(self, sig: MessageModel) -> None:
        self.local_edited_message.emit(sig.uuid)

    def local_undo_edit_message(self, sig: MessageModel) -> None:
        self.local_undo_edited_message.emit(sig.uuid)

    def server_edit_message(self, res: EditMessageResult) -> None:
        if not res.success:
            com: ActionModel = self.server_actions[res.id_attempt]
            self.command.undo_current_command(com.object)
            del self.server_actions[res.id_attempt]
        elif res.sender != self.my_id:
            if res.encryption == "Без шифрования":
                self.db.edit_message(res.uuid, res.message)
            elif res.encryption != "Без шифрования":
                pem = self.db.get_keys()[0]
                rsa_key = RSA.import_key(pem)
                cipher_rsa = PKCS1_OAEP.new(rsa_key)
                enc_key = base64.b64decode(res.encryption_key)
                enc_key_str = cipher_rsa.decrypt(enc_key).decode('utf-8')
                fernet: BaseEncryption = EncryptionFactory.get_class(res.encryption)
                fernet.key = enc_key_str
                new_message = fernet.decryption(res.message)
                res.message = new_message
                self.db.edit_message(res.uuid, res.message)
        else:
            del self.server_actions[res.id_attempt]
        self.server_edited_message.emit(res)
        if res.id_attempt == self._redo_expected_operation:
            self._redo_expected_operation = None

    def server_undo_edit_message(self, res: RestoreResult) -> None:
        if not res.success:
            com: ActionModel = self.server_actions[res.id_attempt]
            self.command.execute_current_command(com.object)
            del self.server_actions[res.id_attempt]
        elif res.message.sender != self.my_id:
            if res.message.encryption == "Без шифрования":
                self.db.edit_message(res.message.uuid, res.message.message)
            elif res.message.encryption != "Без шифрования":
                pem = self.db.get_keys()[0]
                rsa_key = RSA.import_key(pem)
                cipher_rsa = PKCS1_OAEP.new(rsa_key)
                enc_key = base64.b64decode(res.message.encryption_key)
                enc_key_str = cipher_rsa.decrypt(enc_key).decode('utf-8')
                fernet: BaseEncryption = EncryptionFactory.get_class(res.message.encryption)
                fernet.key = enc_key_str
                new_message = fernet.decryption(res.message.message)
                res.message.message = new_message
                self.db.edit_message(res.message.uuid, res.message.message)
        else:
            del self.server_actions[res.id_attempt]
        if self._undo_expected_operation == res.id_attempt:
            self._undo_expected_operation = None
        self.server_undo_edited_message.emit(res)

    def undo_entry_point_operations(self) -> None:
        id_attempt = str(uuid4())
        if self._undo_expected_operation is None and self._redo_expected_operation is None:
            point = self.command.undo()
            if isinstance(point, LocalDeleteCommand):
                self.server_actions[id_attempt] = ActionModel("redo", point)
                self._undo_expected_operation = id_attempt
                self.client_service.send_restore_delete_message(point.id, id_attempt)
            elif isinstance(point, LocalEditCommand):
                if point.new_message.encryption == "Без шифрования":
                    self.server_actions[id_attempt] = ActionModel("redo", point)
                    self._undo_expected_operation = id_attempt
                    self.client_service.send_restore_edit_message(point.new_message.uuid, point.new_message.message, 
                                                                point.new_message.encryption, point.new_message.encryption_key,
                                                                id_attempt)
                elif point.new_message.encryption != "Без шифрования":
                    rsa_key = RSA.import_key(self.recipients_public_key[point.new_message.recipient])
                    fernet: BaseEncryption = EncryptionFactory.get_class(point.new_message.encryption)
                    fernet.generate_key()
                    new_message = fernet.encryption(point.new_message.message)
                    cipher_rsa = PKCS1_OAEP.new(rsa_key)
                    enc_key = base64.b64encode(cipher_rsa.encrypt(fernet.key))
                    enc_key_str = enc_key.decode('utf-8')
                    self.server_actions[id_attempt] = ActionModel("redo", point)
                    self._undo_expected_operation = id_attempt
                    self.client_service.send_restore_edit_message(point.new_message.uuid, new_message, point.new_message.encryption, 
                                                                enc_key_str, id_attempt)

    def redo_entry_point_operations(self) -> None:
        id_attempt = str(uuid4())
        if self._undo_expected_operation is None and self._redo_expected_operation is None:
            point = self.command.redo()
            if isinstance(point, LocalDeleteCommand):
                self.server_actions[id_attempt] = ActionModel("undo", point)
                self._redo_expected_operation = id_attempt
                self.client_service.send_delete_message(point.id, id_attempt)
            elif isinstance(point, LocalEditCommand):
                if point.new_message.encryption == "Без шифрования":
                    self.server_actions[id_attempt] = ActionModel("undo", point)
                    self._redo_expected_operation = id_attempt
                    self.client_service.send_edit_message(point.new_message.uuid, point.new_message.message, 
                                                        point.new_message.encryption, point.new_message.encryption_key,
                                                        id_attempt)
                elif point.new_message.encryption != "Без шифрования":
                    rsa_key = RSA.import_key(self.recipients_public_key[point.new_message.recipient])
                    fernet: BaseEncryption = EncryptionFactory.get_class(point.new_message.encryption)
                    fernet.generate_key()
                    new_message = fernet.encryption(point.new_message.message)
                    cipher_rsa = PKCS1_OAEP.new(rsa_key)
                    enc_key = base64.b64encode(cipher_rsa.encrypt(fernet.key))
                    enc_key_str = enc_key.decode('utf-8')
                    self.server_actions[id_attempt] = ActionModel("undo", point)
                    self._redo_expected_operation = id_attempt
                    self.client_service.send_edit_message(point.new_message.uuid, new_message, 
                                                        point.new_message.encryption, enc_key_str, id_attempt)