from PyQt6.QtCore import QObject, pyqtSignal


class BaseClientService(QObject):
    connection = pyqtSignal(bool)
    registr = pyqtSignal(object)
    authorization = pyqtSignal(object)
    message = pyqtSignal(object)
    public_key_received = pyqtSignal(object)
    deleted = pyqtSignal(object)
    edited = pyqtSignal(object)
    founded_user = pyqtSignal(object)
    key = pyqtSignal(object)
    public_key = pyqtSignal(object)
    restore_delete = pyqtSignal(object)
    restore_edit = pyqtSignal(object)
    def __init__(self) -> None:
        super().__init__()

    def connect(self, host: str, port: int) -> None:
        raise NotImplementedError
    
    def _on_connected(self, con: bool) -> None:
        raise NotImplementedError
    
    def registrate(self, name: str, email: str, password: str) -> None:
        raise NotImplementedError

    def authorize(self, email: str, password: str) -> None:
        raise NotImplementedError

    def request_public_key(self, recipient_id: int) -> None:
        raise NotImplementedError

    def send_message(self, uuid: str, message: str, recipient_id: int, sender_name: str, encryption: str, encryption_key: str) -> None:
        raise NotImplementedError

    def _on_message_recive(self, server_answer: str | bool) -> None:
        raise NotImplementedError

    def send_delete_message(self, uuid: str, id_attempt: str) -> None:
        raise NotImplementedError

    def send_edit_message(self, uuid: str, message: str, encryption: str, encryption_key: str, id_attempt: str) -> None:
        raise NotImplementedError

    def found_user(self, id: int) -> None:
        raise NotImplementedError

    def send_restore_delete_message(self, uuid: str, id_attempt: str) -> None:
        raise NotImplementedError

    def send_restore_edit_message(self, uuid: str, message: str, encryption: str, encryption_key: str, id_attempt: str) -> None:
            raise NotImplementedError