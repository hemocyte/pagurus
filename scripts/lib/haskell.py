"""Reads and evaluates the part of Haskell that hadolint's test suites are written in.

`Module(text).evaluate(name, builtins)` gives the value of a top-level definition:
strings, numbers, lists and tuples as Python's own, constructors as `Con`, and
functions as Python callables of one argument. A `do` block becomes a list of its
statements' values. Anything outside the subset raises, so a spec is never
half-converted.
"""
import re

SYMBOL = r"[!#$%&*+./<=>?@\\^|~:-]"
TOKEN = re.compile(rf"""
    (?P<space>[ \t]+) | (?P<newline>\n)
  | (?P<comment>--+(?!{SYMBOL})[^\n]*) | (?P<block>\{{-)
  | (?P<string>")
  | (?P<char>'(?:[^'\\]|\\[^\n]+?)')
  | (?P<number>\d+(?:\.\d+)?)
  | (?P<name>(?:[A-Z][\w']*\.)*(?:[a-z_][\w']*|[A-Z][\w']*))
  | (?P<implicit>\?[a-z]\w*)
  | (?P<quoted>`[\w.']+`)
  | (?P<special>[()\[\],;{{}}])
  | (?P<symbol>{SYMBOL}+)
""", re.X)
ESCAPES = {"a": "\a", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\v", "\\": "\\", '"': '"', "'": "'"}
CONTROL = {"ESC": "\x1b", "NUL": "\0", "DEL": "\x7f"}
KEYWORDS = {"let", "in", "do", "case", "of", "if", "then", "else", "where"}
FIXITY = {"$": (0, "r"), ".": (9, "r"), "<>": (6, "r"), "++": (5, "r"), ":": (5, "r"), "==": (4, "n"), "/=": (4, "n"),
          "<$>": (4, "l"), "<*>": (4, "l"), ".=": (8, "r"), "+": (6, "l"), "-": (6, "l"), "*": (7, "l"), "%": (7, "l"),
          "`shouldBe`": (1, "n"), "`shouldNotBe`": (1, "n"), "`shouldSatisfy`": (1, "n"), "||": (2, "r"), "&&": (3, "r")}


class Con:
    """A constructor with its positional arguments and named fields."""

    def __init__(self, name, args=(), fields=None):
        self.name, self.args, self.fields = name, list(args), dict(fields or {})

    def __call__(self, arg):
        return Con(self.name, [*self.args, arg], self.fields)

    def __add__(self, other):
        return ("merge", self, other)

    def __eq__(self, other):
        return isinstance(other, Con) and (self.name, self.args, self.fields) == (other.name, other.args, other.fields)

    def __repr__(self):
        return f"{self.name}{self.args or ''}{self.fields or ''}"


class Token:
    def __init__(self, kind, text, line, col, first):
        self.kind, self.text, self.line, self.col, self.first = kind, text, line, col, first


def read_string(text, at):
    """The string literal that starts at `at`, and where it ends."""
    out, at = [], at + 1
    while text[at] != '"':
        if text[at] != "\\":
            out.append(text[at])
            at += 1
            continue
        gap = re.compile(r"\\\s+\\").match(text, at)
        if gap:
            at = gap.end()
            continue
        c = text[at + 1]
        number = re.compile(r"\\(?:x([0-9a-fA-F]+)|o([0-7]+)|(\d+))").match(text, at)
        control = next((k for k in CONTROL if text.startswith(k, at + 1)), None)
        if number:
            base = 16 if number[1] else 8 if number[2] else 10
            out.append(chr(int(number[1] or number[2] or number[3], base)))
            at = number.end()
        elif control:
            out.append(CONTROL[control])
            at += 1 + len(control)
        elif c == "&":
            at += 2
        else:
            out.append(ESCAPES[c])
            at += 2
    return "".join(out), at + 1


def tokenize(text):
    at, line, start, first, out = 0, 1, 0, True, []
    while at < len(text):
        m = TOKEN.match(text, at)
        if not m:
            raise SyntaxError(f"line {line}: {text[at:at + 20]!r}")
        kind, end = m.lastgroup, m.end()
        if kind == "newline":
            line, start, first = line + 1, end, True
        elif kind == "block":
            end = text.index("-}", at) + 2
            line += text.count("\n", at, end)
            if "\n" in text[at:end]:
                start = text.rindex("\n", at, end) + 1
        elif kind not in ("space", "comment"):
            value = m[0]
            if kind == "string":
                value, end = read_string(text, at)
            elif kind == "char":
                value = ESCAPES.get(value[2:-1], value[1:-1]) if value[1] == "\\" else value[1:-1]
            elif kind == "number":
                value = float(value) if "." in value else int(value)
            elif kind == "name" and value in KEYWORDS:
                kind = "keyword"
            out.append(Token(kind, value, line, at - start + 1, first))
            first = False
            if kind == "string":
                line += text.count("\n", at, end)
                if "\n" in text[at:end]:
                    start = text.rindex("\n", at, end) + 1
        at = end
    out.append(Token("end", "", line + 1, 0, True))
    return out


class Parser:
    def __init__(self, text):
        self.tokens, self.at, self.columns, self.item = tokenize(text), 0, [0], -1

    # A token that starts a line at or left of the current block's column ends the
    # item it follows.
    def peek(self):
        t = self.tokens[self.at]
        if t.kind == "end" or (t.first and t.col <= self.columns[-1] and self.at != self.item):
            return Token("stop", "", t.line, t.col, True)
        return t

    def take(self, text=None):
        t = self.peek()
        if text is not None and (t.text != text or t.kind in ("string", "char", "number")):
            raise SyntaxError(f"line {t.line}: expected {text!r}, found {t.kind} {t.text!r}")
        self.at += 1
        return t

    def sees(self, *texts):
        t = self.peek()
        return t.kind in ("special", "symbol", "keyword") and t.text in texts

    def block(self, item):
        t = self.tokens[self.at]
        out = []
        if t.col <= self.columns[-1] and t.first:
            return out
        self.columns.append(t.col)
        while True:
            t = self.tokens[self.at]
            if t.kind == "end" or t.col != self.columns[-1] or not (t.first or not out):
                break
            self.item = self.at
            out.append(item())
        self.columns.pop()
        return out

    def skip_to(self, close):
        depth = 0
        while depth or not self.sees(close):
            depth += (self.peek().text in ("[", "(")) - (self.peek().text in ("]", ")"))
            self.take()

    # Declarations and patterns

    def declaration(self):
        """`(name, parameters, body)`, or `None` for a type signature."""
        start = self.at
        if self.peek().kind == "implicit":
            name = self.take().text
            self.take("=")
            return name, [], self.expression()
        left = self.pattern_atom()
        parameters = []
        while not self.sees("=", "::", ",", "<-", "|"):
            parameters.append(self.pattern_atom())
        if self.sees("::", ","):
            while self.peek().kind != "stop":
                self.at += 1
            return None
        if self.sees("|"):
            while self.peek().kind != "stop":
                self.at += 1
            return left[1], parameters, ("unsupported", "guards")
        self.take("=")
        body = self.expression()
        if self.sees("where"):
            self.take()
            body = ("let", self.block(self.declaration), body)
        if left[0] == "var":
            return left[1], parameters, body
        if parameters:
            raise SyntaxError(f"line {self.tokens[start].line}: pattern with parameters")
        return left, [], body

    def pattern(self):
        head = self.pattern_atom()
        if head[0] == "con":
            while not self.sees("->", "=", ")", ",", "<-"):
                head[2].append(self.pattern_atom())
        return head

    def pattern_atom(self):
        t = self.take()
        if t.text == "(":
            items = []
            while not self.sees(")"):
                items.append(self.pattern())
                if self.sees(","):
                    self.take()
            self.take(")")
            return items[0] if len(items) == 1 else ("tuple", items)
        if t.kind == "name":
            short = t.text.split(".")[-1]
            return ("con", short, []) if short[0].isupper() else ("var", t.text)
        if t.kind in ("string", "number"):
            return ("literal", t.text)
        raise SyntaxError(f"line {t.line}: pattern {t.text!r}")

    # Expressions

    def expression(self):
        parts = [self.operand()]
        while self.peek().kind in ("symbol", "quoted") and not self.sees("=", "->", "<-", "::", "|"):
            parts.append(self.take().text)
            if self.peek().kind == "stop" or self.sees(")"):
                return ("section", parts[-1], self.resolve(parts[:-1]))
            parts.append(self.operand())
        value = self.resolve(parts)
        if self.sees("::"):
            while self.peek().kind != "stop" and not self.sees(")", ",", "]"):
                self.at += 1
        return value

    def resolve(self, parts):
        """Applies operator precedence to operands with operators in between."""
        def climb(at, least):
            left, at = parts[at], at + 1
            while at < len(parts):
                level, side = FIXITY.get(parts[at], (9, "l") if parts[at][0] == "`" else (None, None))
                if level is None:
                    raise SyntaxError(f"operator {parts[at]}")
                if level < least:
                    break
                op = parts[at]
                right, at = climb(at + 1, level if side == "r" else level + 1)
                left = ("operator", op, left, right)
            return left, at

        return climb(0, 0)[0]

    def operand(self):
        if self.sees("\\"):
            self.take()
            parameters = []
            while not self.sees("->"):
                parameters.append(self.pattern_atom())
            self.take("->")
            return ("lambda", parameters, self.expression())
        if self.sees("let"):
            self.take()
            declarations = self.block(self.declaration)
            self.take("in")
            return ("let", declarations, self.expression())
        if self.sees("do"):
            self.take()
            return ("do", self.block(self.statement))
        if self.sees("case"):
            self.take()
            subject = self.expression()
            self.take("of")
            return ("case", subject, self.block(self.alternative))
        if self.sees("if"):
            self.take()
            condition = self.expression()
            self.take("then")
            yes = self.expression()
            self.take("else")
            return ("if", condition, yes, self.expression())
        head = self.atom()
        while self.starts_atom():
            head = ("apply", head, self.atom())
        return head

    def alternative(self):
        pattern = self.pattern()
        self.take("->")
        return pattern, self.expression()

    def statement(self):
        if self.sees("let"):
            self.take()
            declarations = self.block(self.declaration)
            if self.sees("in"):
                self.take()
                return ("run", ("let", declarations, self.expression()))
            return ("bind", declarations)
        start = self.at
        try:
            pattern = self.pattern()
            if self.sees("<-"):
                self.take()
                return ("draw", pattern, self.expression())
        except SyntaxError:
            pass
        self.at = start
        return ("run", self.expression())

    def starts_atom(self):
        return self.peek().kind in ("string", "char", "number", "name", "implicit") or self.sees("(", "[")

    def atom(self):
        t = self.take()
        if t.kind in ("string", "char", "number"):
            value = ("literal", t.text)
        elif t.kind in ("name", "implicit"):
            value = ("var", t.text)
        elif t.text == "[":
            items = []
            while not self.sees("]"):
                items.append(self.expression())
                if self.sees("|"):
                    self.skip_to("]")
                    items = None
                    break
                if self.sees(","):
                    self.take()
            self.take("]")
            value = ("list", items) if items is not None else ("unsupported", "list comprehension")
        elif t.text == "(":
            if self.peek().kind in ("symbol", "quoted") and not self.sees("\\"):
                op = self.take().text
                if self.sees(")"):
                    self.take()
                    return ("operator-function", op)
                value = ("right-section", op, self.expression())
                self.take(")")
                return value
            items = []
            while not self.sees(")"):
                items.append(self.expression())
                if self.sees(","):
                    self.take()
            self.take(")")
            value = items[0] if len(items) == 1 else ("tuple", items)
        else:
            raise SyntaxError(f"line {t.line}: expression {t.text!r}")
        while self.sees("{"):
            self.take()
            fields = []
            while not self.sees("}"):
                name = self.take().text.split(".")[-1]
                self.take("=")
                fields.append((name, self.expression()))
                if self.sees(","):
                    self.take()
            self.take("}")
            value = ("record", value, fields)
        return value


class Thunk:
    def __init__(self, run):
        self.run, self.done = run, False

    def get(self):
        if not self.done:
            self.value, self.done = self.run(), True
        return self.value


class Env:
    def __init__(self, parent=None):
        self.names, self.parent = {}, parent

    def find(self, name):
        env = self
        while env:
            if name in env.names:
                value = env.names[name]
                return value.get() if isinstance(value, Thunk) else value
            env = env.parent
        raise NameError(name)


def implicit(function):
    """Marks a builtin that reads its caller's implicit parameters. It gets the
    environment before its arguments."""
    function.implicit = True
    return function


def lazy(function):
    """Marks a function that gets its argument as a `Thunk` when applied with `$`."""
    function.lazy = True
    return function


class Module:
    def __init__(self, text):
        parser = Parser(text)
        # Skips the module header, pragmas and imports.
        while True:
            t = parser.tokens[parser.at]
            if t.first and t.col == 1 and t.kind == "name" and parser.at + 1 < len(parser.tokens) \
                    and t.text not in ("module", "import"):
                break
            parser.at += 1
        self.declarations = parser.block(parser.declaration)
        if parser.tokens[parser.at].kind != "end":
            t = parser.tokens[parser.at]
            raise SyntaxError(f"line {t.line}: {t.text!r}")

    def evaluate(self, name, builtins):
        base = Env()
        base.names.update(builtins)
        env = Env(base)
        self.declare(self.declarations, env)
        return env.find(name)

    def declare(self, declarations, env):
        for declaration in declarations:
            if declaration is None:
                continue
            name, parameters, body = declaration
            if isinstance(name, tuple):
                value = Thunk(lambda body=body: self.eval(body, env))
                self.destructure(name, value, env)
            else:
                node = ("lambda", parameters, body) if parameters else body
                env.names[name] = Thunk(lambda node=node: self.eval(node, env))

    def destructure(self, pattern, thunk, env):
        if pattern[0] != "tuple":
            raise SyntaxError(f"pattern {pattern}")
        for i, part in enumerate(pattern[1]):
            env.names[part[1]] = Thunk(lambda i=i: thunk.get()[i])

    def match(self, pattern, value, env):
        kind = pattern[0]
        if kind == "var":
            env.names[pattern[1]] = value
            return True
        if kind == "tuple":
            return all(self.match(p, v, env) for p, v in zip(pattern[1], value))
        if kind == "literal":
            return pattern[1] == value
        return isinstance(value, Con) and value.name == pattern[1] and len(value.args) == len(pattern[2]) and \
            all(self.match(p, v, env) for p, v in zip(pattern[2], value.args))

    def eval(self, node, env):
        kind = node[0]
        if kind == "literal":
            return node[1]
        if kind == "var":
            return self.name(node[1], env)
        if kind == "list":
            return [self.eval(x, env) for x in node[1]]
        if kind == "tuple":
            return tuple(self.eval(x, env) for x in node[1])
        if kind == "apply":
            return self.apply(self.eval(node[1], env), self.eval(node[2], env))
        if kind == "operator" and node[1] == "$":
            function = self.eval(node[2], env)
            if getattr(function, "lazy", False):
                return function(Thunk(lambda: self.eval(node[3], env)))
            return self.apply(function, self.eval(node[3], env))
        if kind == "operator":
            return self.operate(node[1], self.eval(node[2], env), self.eval(node[3], env), env)
        if kind == "operator-function":
            return lambda a: lambda b: self.operate(node[1], a, b, env)
        if kind == "section":
            left = self.eval(node[2], env)
            return lambda b: self.operate(node[1], left, b, env)
        if kind == "right-section":
            right = self.eval(node[2], env)
            return lambda a: self.operate(node[1], a, right, env)
        if kind == "lambda":
            def bind(parameters, scope):
                if not parameters:
                    return self.eval(node[2], scope)

                def call(value):
                    inner = Env(scope)
                    if not self.match(parameters[0], value, inner):
                        raise ValueError("no match")
                    return bind(parameters[1:], inner)
                return call
            return bind(node[1], env)
        if kind == "let":
            inner = Env(env)
            self.declare(node[1], inner)
            return self.eval(node[2], inner)
        if kind == "do":
            out, scope = [], env
            for statement in node[1]:
                if statement[0] == "bind":
                    scope = Env(scope)
                    self.declare(statement[1], scope)
                elif statement[0] == "draw":
                    value = self.eval(statement[2], scope)
                    scope = Env(scope)
                    self.match(statement[1], value, scope)
                else:
                    out.append(self.eval(statement[1], scope))
            return out
        if kind == "case":
            subject = self.eval(node[1], env)
            for pattern, body in node[2]:
                inner = Env(env)
                if self.match(pattern, subject, inner):
                    return self.eval(body, inner)
            raise ValueError(f"no alternative for {subject!r}")
        if kind == "if":
            return self.eval(node[2] if self.eval(node[1], env) == Con("True") else node[3], env)
        if kind == "record":
            value = self.eval(node[1], env)
            fields = {name: self.eval(x, env) for name, x in node[2]}
            return Con(value.name, value.args, {**value.fields, **fields})
        raise SyntaxError(kind)

    def name(self, name, env):
        for candidate in (name, name.split(".")[-1]):
            try:
                value = env.find(candidate)
                return value(env) if getattr(value, "implicit", False) else value
            except NameError:
                pass
        short = name.split(".")[-1]
        if short[0].isupper():
            return Con(short)
        raise NameError(name)

    def apply(self, function, argument):
        if not callable(function):
            raise TypeError(f"{function!r} applied to {argument!r}")
        return function(argument)

    def operate(self, op, a, b, env):
        if op == "$":
            return self.apply(a, b)
        if op == ".":
            return lambda x: self.apply(a, self.apply(b, x))
        if op in ("<>", "++"):
            return a + b
        if op == ":":
            return [a, *b]
        if op in ("<$>",):
            return [self.apply(a, x) for x in b]
        if op == ".=":
            return (a, b)
        if op in ("==", "/="):
            return Con(str((a == b) == (op == "==")))
        if op[0] == "`":
            return self.apply(self.apply(self.name(op[1:-1], env), a), b)
        raise SyntaxError(f"operator {op}")
