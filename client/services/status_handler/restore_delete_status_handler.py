from .base_status_handler              import BaseStatusHandler
from common.dto.restore_result         import RestoreResult
from common.models.message_model       import MessageModel
from .status_factory                   import StatusFactory


@StatusFactory.register_handler(['restored_delete_message', 'mistake_on_restore_delete_message', 'no_rights_restore_delete', 'no_such_message_restore_delete', 
                                 'login_wasnt_successful_restore_delete','invalid_restore_request_format_delete'])
class RestoreDeleteStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "restore_delete"

    def form_answer(self) -> RestoreResult | None:
        if self.dict_server_answer.get('status', None) == 'restored_delete_message':
            message: dict = self.dict_server_answer.get('message', None)
            if message is not None:
                model = MessageModel.from_dict(message)
                if model is not None:
                    return RestoreResult(True, model.uuid, model, None, self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'mistake_on_restore_delete_message':
            return RestoreResult(False, self.dict_server_answer.get('uuid', None), None,'mistake_on_restore_delete_message',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'no_rights_restore_delete':
            return RestoreResult(False, self.dict_server_answer.get('uuid', None), None, 'no_rights_restore_delete',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'no_such_message_restore_delete':
            return RestoreResult(False, self.dict_server_answer.get('uuid', None), None, 'no_such_message_restore_delete',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'login_wasnt_successful_restore_delete':
            return RestoreResult(False, self.dict_server_answer.get('uuid', None), None, 'login_wasnt_successful_restore_delete',
                    self.dict_server_answer.get('id_attempt', None))
        elif self.dict_server_answer.get('status', None) == 'invalid_restore_request_format_delete':
            return RestoreResult(False, self.dict_server_answer.get('uuid', None), None, 'invalid_restore_request_format_delete' , None)