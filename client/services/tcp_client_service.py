from PyQt6.QtCore                        import pyqtSignal
from .base_client_service                import BaseClientService
from common.dto.message_request          import MessageRequest
from .status_handler.status_factory      import StatusFactory
from ..network.tcp_client_thread         import TcpClientThread
from ..network.tcp_client_worker         import TcpClientWorker
import json


class TcpClientService(BaseClientService):
    connection = pyqtSignal(bool)
    registr = pyqtSignal(object)
    authorization = pyqtSignal(object)
    message = pyqtSignal(object)
    deleted = pyqtSignal(object)
    edited = pyqtSignal(object)
    founded_user = pyqtSignal(object)
    key = pyqtSignal(object)
    public_key = pyqtSignal(object)
    restore_delete = pyqtSignal(object)
    restore_edit = pyqtSignal(object)
    def __init__(self, public_key: str, private_key: str) -> None:
        super().__init__()
        self.public_key = public_key
        self.private_key = private_key
        self.factory = StatusFactory()
        self.mapping = {
            "authorization": self.authorization,
            "deleted": self.deleted,
            "edited": self.edited,
            "founded_user": self.founded_user,
            "key": self.key,
            "message": self.message,
            "registr": self.registr,
            "restore_delete": self.restore_delete,
            "restore_edit": self.restore_edit,
        }
        
    def connect(self, host: str, port: int) -> None:
        self.tcp_worker = TcpClientWorker(host, port)
        self.tcp_thread = TcpClientThread(self.tcp_worker)
        self.tcp_thread.start()
        self.tcp_worker.read_signal.connect(self._on_message_recive)
        self.tcp_worker.connection.connect(self._on_connected)

    def _on_connected(self, con: bool) -> None:
        self.connection.emit(True) if con else self.connection.emit(False)

    def registrate(self, name: str, email: str, password: str) -> None:
        reg_message = json.dumps({'status': 'reg', 'user': name, 'email': email, 'public_key': self.public_key, 'password': password})
        self.tcp_worker.write(reg_message)

    def authorize(self, email: str, password: str) -> None:
        auth_message = json.dumps({'status': 'auth', 'email': email, 'password': password})
        self.tcp_worker.write(auth_message)

    def request_public_key(self, recipient_id: int) -> None:
        auth_message = json.dumps({'status': 'get_public_key', 'recipient': recipient_id})
        self.tcp_worker.write(auth_message)

    def send_message(self, uuid: str, message: str, recipient_id: int, sender_name: str, encryption: str, encryption_key: str) -> None:
        send_message = json.dumps(MessageRequest(uuid, message, recipient_id, sender_name, encryption, encryption_key).to_dict())
        self.tcp_worker.write(send_message)

    def _on_message_recive(self, server_answer: str | bool) -> None:
        handler = None
        dict_server_answer: dict = json.loads(server_answer)
        if dict_server_answer.get('status', None) != None:
            handler = self.factory.get_class(dict_server_answer['status'], dict_server_answer)
        elif dict_server_answer.get('message', None) != None:
            handler = self.factory.get_class('message', dict_server_answer)
        if handler is not None:
            sig = self.mapping[handler.signal]
            ans = handler.form_answer()
            if ans is not None:
                sig.emit(ans)

    def send_delete_message(self, uuid: str, id_attempt: str) -> None:
        send_message = json.dumps({'status': 'delete_message', 'uuid': uuid, 'id_attempt': id_attempt})
        self.tcp_worker.write(send_message)

    def send_edit_message(self, uuid: str, message: str, encryption: str, encryption_key: str, id_attempt: str) -> None:
        send_message = json.dumps({'status': 'edit_message', 'uuid': uuid, 'message': message,
                                   'encryption': encryption, 'encryption_key': encryption_key, 'id_attempt': id_attempt})
        self.tcp_worker.write(send_message)

    def send_restore_delete_message(self, uuid: str, id_attempt: str) -> None:
        send_message = json.dumps({'status': 'restore_delete_message', 'uuid': uuid, 'id_attempt': id_attempt})
        self.tcp_worker.write(send_message)

    def send_restore_edit_message(self, uuid: str, message: str, encryption: str, encryption_key: str, id_attempt: str) -> None:
        send_message = json.dumps({'status': 'restore_edit_message', 'uuid': uuid, 'message': message, 
                                   'encryption': encryption, 'encryption_key': encryption_key, 'id_attempt': id_attempt})
        self.tcp_worker.write(send_message)

    def found_user(self, id: int) -> None:
        found_user_message = json.dumps({'status': 'found_user', 'id': id})
        self.tcp_worker.write(found_user_message)