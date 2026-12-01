from .base_command import BaseCommand


class LocalCommandManager():
    def __init__(self) -> None:
        self.undo_stack = []#стек отмены
        self.redo_stack = []#стек повтора

    def execute(self, command: BaseCommand) -> bool:
        flag = command.execute()
        if flag:
            self.redo_stack.clear()
            self.undo_stack.append(command)
        return flag
        
    def undo(self) -> BaseCommand | None:
        if self.undo_stack:
            command: BaseCommand = self.undo_stack[-1]
            flag = command.undo()
            if flag:
                self.undo_stack.pop(-1)
                self.redo_stack.append(command)
                return command
        return None

    def redo(self) -> BaseCommand | None:
        if self.redo_stack:
            command: BaseCommand = self.redo_stack[-1]
            flag = command.execute()
            if flag:
                self.redo_stack.pop(-1) 
                self.undo_stack.append(command)
                return command
            else:
                return None
        else:
            return None

    def execute_current_command(self, command: BaseCommand) -> BaseCommand | None:
        if command in self.redo_stack:
            flag = command.execute()
            if flag:
                self.redo_stack.pop(self.redo_stack.index(command))
                self.undo_stack.append(command)
                return command
            else:
                return None
        else:
            return None

    def undo_current_command(self, command: BaseCommand) -> bool:
        if command in self.undo_stack:
            flag = command.undo()
            if flag:
                self.undo_stack.pop(self.undo_stack.index(command))
                self.redo_stack.append(command)
            return flag
        else:
            return False
