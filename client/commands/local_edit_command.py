from .base_command                                      import BaseCommand
from ..repositories.base_client_message_repository      import BaseClientMessageRepository
from PyQt6.QtCore                                       import pyqtSignal
from common.models.message_model                        import MessageModel


class LocalEditCommand(BaseCommand):
    edit_message = pyqtSignal(object)
    unded = pyqtSignal(MessageModel)
    def __init__(self, id: str, db: BaseClientMessageRepository, message: str) -> None:
        super().__init__()
        self.id = id
        self.db = db
        self.message = message
        self.old_massage = None
        self.new_message = None

    def execute(self) -> bool:
        output = self.db.edit_message(self.id, self.message)
        if output is not None:
            old, edited = output
            if isinstance(edited, MessageModel):
                self.old_massage = old
                self.new_message = edited
                self.edit_message.emit(self.new_message)
                return True
            else:
                return False
        else:
            return False

    def undo(self) -> bool:
        output = self.db.edit_message(self.id, self.old_massage.message)
        if output is not None:
            old, edited = output
            if isinstance(edited, MessageModel):
                self.old_massage = old
                self.new_message = edited
                self.unded.emit(self.new_message)
                return True
            else:
                return False
        else:
            return False