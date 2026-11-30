from __future__                       import annotations
from dataclasses                      import dataclass
from common.models.message_model      import MessageModel


@dataclass
class RestoreResult:
    success: bool
    uuid: str | None
    message: MessageModel | None
    error: str | None
    id_attempt: str | None