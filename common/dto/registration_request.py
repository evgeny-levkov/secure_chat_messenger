from __future__       import annotations
from dataclasses      import dataclass


@dataclass
class RegistrationRequest:
    user: str
    email: str
    public_key: str
    password: str

    def to_dict(self) -> dict[str, str]:
        return {'status': 'reg', 'user': self.user, 'email': self.email, 'public_key': self.public_key, 'password': self.password}

    @classmethod
    def from_dict(cls, model: dict[str, str]) -> RegistrationRequest | None:
        try:
            return cls(model['user'], model['email'], model['public_key'], model['password'])
        except Exception as e:
            print(f'Ошибка создания RegistrationRequest: {e}')
            return None