from __future__                        import annotations
from dataclasses                       import dataclass
from client.commands.base_command      import BaseCommand



@dataclass
class ActionModel:
    action: str
    object: BaseCommand