from PyQt6.QtCore import QObject


class BaseCommand(QObject):
    def __init__(self) -> None:
        super().__init__()

    def execute(self) -> bool:
        raise NotImplementedError()

    def undo(self) -> bool:
        raise NotImplementedError()