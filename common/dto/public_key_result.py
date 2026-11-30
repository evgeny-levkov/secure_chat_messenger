from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class PublicKeyResult:
    success: bool
    public_key: str | None
    recipient: int | None
    error: str | None