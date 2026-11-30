from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class AuthRequest:
    email: str
    password: str

    def to_dict(self) -> dict[str, str]:
        return {'status': 'auth', 'email': self.email, 'password': self.password}

    @classmethod
    def from_dict(cls, model: dict[str, str]) -> AuthRequest | None:
        try:
            return cls(model['email'], model['password'])
        except Exception as e:
            print(f'Ошибка создания AuthRequest: {e}')
            return None