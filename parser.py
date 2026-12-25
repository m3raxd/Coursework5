from lexer import lex, ProgramError


class Parser:
    def __init__(self, source):
        self.tokens, self.symbols = lex(source)
        self.pos = 0
        self.code = []

    @property
    def token(self):
        return self.tokens[self.pos]

    def take(self, kind):
        if self.token.kind != kind:
            raise ProgramError(f"Ожидалось {kind}, получено {self.token.text or 'конец файла'}", self.token.line, self.token.column)
        token = self.token
        self.pos += 1
        return token

    def emit(self, op, arg=None):
        self.code.append((op, arg))

    def variable(self):
        token = self.take("id")
        if not self.symbols.slots[token.symbol_index].declared:
            raise ProgramError(f"Переменная {token.text} не объявлена", token.line, token.column)
        return token.symbol_index

    def parse(self):
        self.take("begin")
        while self.token.kind == "integer":
            self.take("integer")
            while True:
                token = self.take("id")
                symbol = self.symbols.slots[token.symbol_index]
                if symbol.declared:
                    raise ProgramError(f"Повторное объявление {symbol.name}", token.line, token.column)
                symbol.declared = True
                if self.token.kind != ",":
                    break
                self.take(",")
            self.take(";")
        self.statements("end")
        self.take("end")
        self.take("eof")
        return self.code, self.symbols

    def statements(self, end):
        while self.token.kind != end:
            if self.token.kind in ("end", "until", "eof"):
                self.take(end)
            self.statement()

    def statement(self):
        kind = self.token.kind
        if kind == "id":
            name = self.variable()
            self.take(":=")
            self.expression()
            self.take(";")
            self.emit("SET", name)
        elif kind in ("read", "write"):
            self.take(kind)
            self.take("(")
            count = 0
            while True:
                if kind == "read":
                    self.emit("READ", self.variable())
                else:
                    self.expression()
                count += 1
                if self.token.kind != ",":
                    break
                self.take(",")
            self.take(")")
            self.take(";")
            if kind == "write":
                self.emit("WRITE", count)
        elif kind == "repeat":
            self.take("repeat")
            start = len(self.code)
            self.statement()
            self.statements("until")
            self.take("until")
            self.expression()
            op = self.token.kind
            if op not in ("<", ">", "="):
                raise ProgramError("Ожидался знак сравнения", self.token.line, self.token.column)
            self.take(op)
            self.expression()
            self.take(";")
            self.emit({"<": "CMPL", ">": "CMPG", "=": "CMPE"}[op])
            self.emit("JZ", start)
        elif kind == "begin":
            self.take("begin")
            self.statements("end")
            self.take("end")
        else:
            raise ProgramError("Ожидался оператор", self.token.line, self.token.column)

    def expression(self):
        self.factor()
        while self.token.kind in ("+", "-"):
            op = self.token.kind
            self.take(op)
            self.factor()
            self.emit("ADD" if op == "+" else "SUB")

    def factor(self):
        kind = self.token.kind
        if kind == "number":
            token = self.take(kind)
            try:
                value = int(token.text)
            except ValueError:
                raise ProgramError("Слишком длинная целая константа", token.line, token.column) from None
            self.emit("CONST", value)
        elif kind == "id":
            self.emit("LOAD", self.variable())
        elif kind == "(":
            self.take("(")
            self.expression()
            self.take(")")
        elif kind in ("+", "-"):
            self.take(kind)
            self.factor()
            if kind == "-":
                self.emit("NEG")
        else:
            raise ProgramError("Ожидалось число или переменная", self.token.line, self.token.column)


def compile_source(source):
    parser = Parser(source)
    try:
        return parser.parse()
    except RecursionError:
        token = parser.token
        raise ProgramError("Слишком большая вложенность", token.line, token.column) from None
