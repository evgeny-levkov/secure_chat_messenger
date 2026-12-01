from .base_status_handler          import BaseStatusHandler
from common.dto.delete_result      import DeleteResult
from .status_factory               import StatusFactory


@StatusFactory.register_handler(['delete_message', 'mistake_on_delete_message', 'no_rights_delete', 'no_such_message_delete', 
                                 'login_wasnt_successful_delete','invalid_delete_request_format'])
class DeleteStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "deleted"

    def form_answer(self) -> DeleteResult:
        if self.dict_server_answer.get('status', None) == 'delete_message':
           return DeleteResult(True, self.dict_server_answer.get('uuid', None), None, self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'mistake_on_delete_message':
            return DeleteResult(False, None, 'mistake_on_delete_message', self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'no_rights_delete':
            return DeleteResult(False, None, 'no_rights_delete', self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'no_such_message_delete':
            return DeleteResult(False, None, 'no_such_message_delete', self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'login_wasnt_successful_delete':
            return DeleteResult(False, None, 'login_wasnt_successful_delete', self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'invalid_delete_request_format':
            return DeleteResult(False, None, 'invalid_delete_request_format', None)