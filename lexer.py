from dataclasses import dataclass


class ProgramError(Exception):
    def __init__(self, message, line, column):
        super().__init__(f"Строка {line}, столбец {column}: {message}")


@dataclass
class Token:
    kind: str
    text: str
    line: int
    column: int
    symbol_index: int | None = None


@dataclass
class Symbol:
    name: str
    declared: bool = False


class SymbolTable:
    def __init__(self):
        self.slots = [None] * 101

    def find(self, name):
        index = sum(ord(c) for c in name) % len(self.slots)
        for _ in range(len(self.slots)):
            symbol = self.slots[index]
            if symbol is None or symbol.name == name:
                return index
            index = (index + 1) % len(self.slots)
        raise ValueError("Таблица идентификаторов заполнена")

    def add(self, name):
        index = self.find(name)
        if self.slots[index] is None:
            self.slots[index] = Symbol(name)
        return index


KEYWORDS = set("begin end integer repeat until read write".split())


def lex(source):
    tokens = []
    symbols = SymbolTable()
    lines = source.split("\n")
    for line_no, line in enumerate(lines, 1):
        line = line.split("//", 1)[0]
        i = 0
        while i < len(line):
            c = line[i]
            if c.isspace():
                i += 1
                continue
            start = i
            symbol_index = None
            if c.isascii() and c.isalpha():
                i += 1
                while i < len(line) and line[i].isascii() and (line[i].isalnum() or line[i] == "_"):
                    i += 1
                word = line[start:i]
                kind = word if word in KEYWORDS else "id"
                if kind == "id":
                    try:
                        symbol_index = symbols.add(word)
                    except ValueError as error:
                        raise ProgramError(str(error), line_no, start + 1) from None
            elif c in "0123456789":
                i += 1
                while i < len(line) and line[i] in "0123456789":
                    i += 1
                word, kind = line[start:i], "number"
            elif line[i:i + 2] == ":=":
                word = kind = ":="
                i += 2
            elif c in "+-<>=(),;":
                word = kind = c
                i += 1
            else:
                raise ProgramError(f"Недопустимый символ {c!r}", line_no, start + 1)
            tokens.append(Token(kind, word, line_no, start + 1, symbol_index))
    tokens.append(Token("eof", "", len(lines), len(lines[-1]) + 1))
    return tokens, symbols
