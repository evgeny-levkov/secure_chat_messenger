from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class FoundUserResult:
    success: bool
    id: int | None
    name: str | None
    error: str | None