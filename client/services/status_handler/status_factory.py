from .base_status_handler      import BaseStatusHandler
from typing                    import Callable


class StatusFactory:
    _handlers: dict[str, type[BaseStatusHandler]] = {}
    @classmethod
    def register_handler(cls, status: list[str]) -> Callable:
        def decorator(class_name: BaseStatusHandler) -> type[BaseStatusHandler]:
            for st in status:
                cls._handlers[st] = class_name
            return class_name
        return decorator

    @classmethod
    def get_class(cls, name: str, dict_server_answer: dict) -> BaseStatusHandler | None:
        try:
            return cls._handlers[name](dict_server_answer)
        except KeyError as e:
            print(f'Ошибка: {e}')
            return None