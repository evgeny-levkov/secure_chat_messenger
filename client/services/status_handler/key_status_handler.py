from .base_status_handler              import BaseStatusHandler
from common.dto.public_key_result      import PublicKeyResult
from .status_factory                   import StatusFactory


@StatusFactory.register_handler(['no_public_key', 'return_public_key'])
class KeyStatusHandler(BaseStatusHandler):
    def __init__(self, dict_server_answer: dict) -> None:
        super().__init__(dict_server_answer)
        self.signal = "key"

    def form_answer(self) -> PublicKeyResult:
        if self.dict_server_answer.get('status', None) == 'no_public_key':
            return PublicKeyResult(False, None, self.dict_server_answer.get('recipient', None), 'no_public_key')
        elif self.dict_server_answer.get('status', None) == 'return_public_key':
            return PublicKeyResult(True, self.dict_server_answer.get('public_key', None), self.dict_server_answer.get('recipient', None), None)