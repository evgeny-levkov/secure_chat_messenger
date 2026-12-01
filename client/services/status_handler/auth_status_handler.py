from .base_status_handler            import BaseStatusHandler
from common.dto.reg_auth_result      import RegAuthResult
from .status_factory                 import StatusFactory


@StatusFactory.register_handler(['auth_success', 'mistake_on_password', 'no_such_user_auth', 'invalid_auth_request_format'])
class AuthStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "authorization"

    def form_answer(self) -> RegAuthResult:
        if self.dict_server_answer.get('status', None) == 'auth_success':
            return RegAuthResult(True, self.dict_server_answer.get('user_id', None), None)
        elif self.dict_server_answer.get('status', None) == 'mistake_on_password':
            return RegAuthResult(False, None, 'mistake_on_password')
        elif self.dict_server_answer.get('status', None) == 'no_such_user_auth':
            return RegAuthResult(False, None, 'no_such_user_auth')
        elif self.dict_server_answer.get('status', None) == 'invalid_auth_request_format':
            return RegAuthResult(False, None, 'invalid_auth_request_format')