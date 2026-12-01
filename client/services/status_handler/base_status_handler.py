from abc import ABC, abstractmethod


class BaseStatusHandler(ABC):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__()
        self.dict_server_answer = dict_server_answer
        self.signal = None

    @abstractmethod
    def form_answer(self) -> object:
        pass