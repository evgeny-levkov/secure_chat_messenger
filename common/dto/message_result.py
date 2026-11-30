from __future__        import annotations
from dataclasses       import dataclass


@dataclass
class MessageResult:
    success: bool
    uuid: str | None