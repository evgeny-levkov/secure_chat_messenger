from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class EditMessageResult:
    success: bool
    uuid: str | None
    message: str | None
    sender: int | None
    encryption: str | None
    encryption_key: str | None
    error: str | None
    id_attempt: str | None