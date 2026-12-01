from .base_status_handler              import BaseStatusHandler
from common.dto.found_user_result      import FoundUserResult
from .status_factory                   import StatusFactory


@StatusFactory.register_handler(['take_user_name', 'user_not_founded'])
class FoundStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "founded_user"

    def form_answer(self) -> FoundUserResult:
        if self.dict_server_answer.get('status', None) == 'take_user_name':
            return FoundUserResult(True, self.dict_server_answer.get('id',None), self.dict_server_answer.get('name', None), None)
        elif self.dict_server_answer.get('status', None) == 'user_not_founded':
            return FoundUserResult(False, None, None, 'user_not_founded')