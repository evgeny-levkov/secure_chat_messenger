from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class RegAuthResult:
    success: bool
    user_id: int | None
    error: str | None