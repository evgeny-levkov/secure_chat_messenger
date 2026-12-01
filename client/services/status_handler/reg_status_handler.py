from .base_status_handler            import BaseStatusHandler
from common.dto.reg_auth_result      import RegAuthResult
from .status_factory                 import StatusFactory


@StatusFactory.register_handler(['reg_success', 'mistake_on_create_user', 'invalid_reg_request_format'])
class RegStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "registr"

    def form_answer(self) -> RegAuthResult:
        if self.dict_server_answer.get('status', None) == 'reg_success':
            return RegAuthResult(True, self.dict_server_answer.get('user_id', None), None)
        elif self.dict_server_answer.get('status', None) == 'mistake_on_create_user':
            return RegAuthResult(False, None, 'mistake_on_create_user')
        elif self.dict_server_answer.get('status', None) == 'invalid_reg_request_format':
            return RegAuthResult(False, None, 'invalid_reg_request_format')