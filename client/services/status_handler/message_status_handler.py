from .base_status_handler             import BaseStatusHandler
from common.models.message_model      import MessageModel
from common.dto.message_result        import MessageResult
from .status_factory                  import StatusFactory


@StatusFactory.register_handler(['message', 'no_such_user_mes'])
class MessageStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "message"

    def form_answer(self) -> MessageModel | MessageResult | None:
        if self.dict_server_answer.get('message', None) != None:
            return MessageModel.from_dict(self.dict_server_answer)
        elif self.dict_server_answer.get('status', None) == 'no_such_user_mes':
            return MessageResult(False, self.dict_server_answer.get('uuid', None))