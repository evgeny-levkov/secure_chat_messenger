from .base_status_handler                import BaseStatusHandler
from common.dto.edit_message_result      import EditMessageResult
from .status_factory                     import StatusFactory


@StatusFactory.register_handler(['edit_message', 'mistake_on_edit_message', 'no_rights_edit', 'no_such_message_edit', 
                                 'login_wasnt_successful_edit','invalid_edit_request_format'])
class EditStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "edited"

    def form_answer(self) -> EditMessageResult:
        if self.dict_server_answer.get('status', None) == 'edit_message':
            return EditMessageResult(True, self.dict_server_answer.get('uuid', None), self.dict_server_answer.get('message', None), 
                    self.dict_server_answer.get('sender', None), self.dict_server_answer.get('encryption', None), 
                    self.dict_server_answer.get('encryption_key', None), None, self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'mistake_on_edit_message':
            return EditMessageResult(False, None, None, None, None, None, 'mistake_on_edit_message', 
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'no_rights_edit':
            return EditMessageResult(False, None, None, None, None, None, 'no_rights_edit',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'no_such_message_edit':
            return EditMessageResult(False, None, None, None, None, None,'no_such_message_edit',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'login_wasnt_successful_edit':
            return EditMessageResult(False, None, None, None, None, None, 'login_wasnt_successful_edit',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'invalid_edit_request_format':
            return EditMessageResult(False, None, None, None, None, None, 'invalid_edit_request_format', None)