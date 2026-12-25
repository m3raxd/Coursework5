class Interpreter:
    def __init__(self, code, symbols):
        self.code = code
        self.pc = 0
        self.stack = []
        self.symbols = symbols
        self.values = [None] * len(symbols.slots)

    @property
    def variables(self):
        return {
            symbol.name: value
            for symbol, value in zip(self.symbols.slots, self.values)
            if symbol is not None and symbol.declared
        }

    def show_code(self, current=None):
        print("ПОЛИЗ")
        for index, (op, arg) in enumerate(self.code):
            marker = "->" if index == current else "  "
            if op in ("LOAD", "SET", "READ"):
                arg = self.symbols.slots[arg].name
            print(f"{marker} {index:03} {op}", "" if arg is None else arg)

    def step(self):
        if self.pc >= len(self.code):
            return False
        op, arg = self.code[self.pc]
        self.pc += 1
        if op == "CONST":
            self.stack.append(arg)
        elif op == "LOAD":
            if self.values[arg] is None:
                raise ValueError(f"Переменная {self.symbols.slots[arg].name} не инициализирована")
            self.stack.append(self.values[arg])
        elif op == "SET":
            self.values[arg] = self.stack.pop()
        elif op == "READ":
            name = self.symbols.slots[arg].name
            try:
                self.values[arg] = int(input(f"{name} = "))
            except ValueError:
                raise ValueError(f"Для {name} требуется целое число") from None
            except EOFError:
                raise ValueError(f"Нет входного значения для {name}") from None
        elif op == "WRITE":
            print(*self.stack[-arg:])
            del self.stack[-arg:]
        elif op == "NEG":
            self.stack[-1] = -self.stack[-1]
        elif op == "JMP":
            self.pc = arg
        elif op == "JZ":
            if not self.stack.pop():
                self.pc = arg
        else:
            right = self.stack.pop()
            left = self.stack.pop()
            if op == "ADD":
                value = left + right
            elif op == "SUB":
                value = left - right
            elif op == "CMPL":
                value = left < right
            elif op == "CMPG":
                value = left > right
            elif op == "CMPE":
                value = left == right
            else:
                raise ValueError(f"Неизвестная команда {op}")
            self.stack.append(value)
        return True

    def run(self):
        while self.step():
            pass
