from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class DeleteResult:
    success: bool
    uuid: str | None
    error: str | None
    id_attempt: str | None 