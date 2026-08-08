from .errors import PyxSyntaxError
from .token import KEYWORDS, SourcePos, Token, TokenKind

TWO = {
    "==": TokenKind.EQEQ,
    "!=": TokenKind.NE,
    ">=": TokenKind.GTE,
    "<=": TokenKind.LTE,
    "&&": TokenKind.AND,
    "||": TokenKind.OR,
}

ONE = {
    "(": TokenKind.LPAREN,
    ")": TokenKind.RPAREN,
    "{": TokenKind.LBRACE,
    "}": TokenKind.RBRACE,
    "[": TokenKind.LBRACKET,
    "]": TokenKind.RBRACKET,
    ",": TokenKind.COMMA,
    ";": TokenKind.SEMICOLON,
    ":": TokenKind.COLON,
    ".": TokenKind.DOT,
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.STAR,
    "/": TokenKind.SLASH,
    "%": TokenKind.PERCENT,
    "=": TokenKind.EQUAL,
    ">": TokenKind.GT,
    "<": TokenKind.LT,
    "!": TokenKind.BANG,
}

class Lexer:
    def __init__(self, source, filename="<memory>"):
        self.source = source
        self.filename = filename
        self.i = 0
        self.line = 1
        self.col = 1

    def tokenize(self):
        tokens = []
        while not self.eof():
            c = self.peek()

            if c in " \t\r":
                self.advance()
                continue

            if c == "\n":
                self.i += 1
                self.line += 1
                self.col = 1
                continue

            if c == "/" and self.peek(1) == "/":
                while not self.eof() and self.peek() != "\n":
                    self.advance()
                continue

            if c == "/" and self.peek(1) == "*":
                self.skip_block_comment()
                continue

            if c.isalpha() or c == "_":
                tokens.append(self.identifier())
                continue

            if c.isdigit():
                tokens.append(self.number())
                continue

            if c in ("'", '"'):
                tokens.append(self.string())
                continue

            two = c + self.peek(1)
            if two in TWO:
                pos = self.pos()
                self.advance()
                self.advance()
                tokens.append(Token(TWO[two], two, pos))
                continue

            if c in ONE:
                pos = self.pos()
                self.advance()
                tokens.append(Token(ONE[c], c, pos))
                continue

            raise PyxSyntaxError(f"{self.filename}:{self.line}:{self.col}: caractere inesperado {c!r}")

        tokens.append(Token(TokenKind.EOF, "", self.pos()))
        return tokens

    def identifier(self):
        pos = self.pos()
        value = ""
        while not self.eof() and (self.peek().isalnum() or self.peek() == "_"):
            value += self.advance()
        return Token(KEYWORDS.get(value, TokenKind.IDENT), value, pos)

    def number(self):
        pos = self.pos()
        value = ""
        has_dot = False
        while not self.eof() and (self.peek().isdigit() or self.peek() == "."):
            if self.peek() == ".":
                if has_dot:
                    break
                has_dot = True
            value += self.advance()
        return Token(TokenKind.NUMBER, float(value) if has_dot else int(value), pos)

    def string(self):
        quote = self.advance()
        pos = self.pos()
        value = ""
        while not self.eof() and self.peek() != quote:
            if self.peek() == "\\":
                self.advance()
                if self.eof():
                    break
                esc = self.advance()
                value += {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'"}.get(esc, esc)
            else:
                value += self.advance()
        if self.eof():
            raise PyxSyntaxError(f"{self.filename}:{pos.line}:{pos.col}: string não terminada")
        self.advance()
        return Token(TokenKind.STRING, value, pos)

    def skip_block_comment(self):
        self.advance()
        self.advance()
        while not self.eof():
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return
            if self.peek() == "\n":
                self.i += 1
                self.line += 1
                self.col = 1
            else:
                self.advance()
        raise PyxSyntaxError(f"{self.filename}:{self.line}:{self.col}: comentário de bloco não terminado")

    def peek(self, offset=0):
        idx = self.i + offset
        if idx >= len(self.source):
            return "\0"
        return self.source[idx]

    def advance(self):
        c = self.source[self.i]
        self.i += 1
        self.col += 1
        return c

    def pos(self):
        return SourcePos(self.line, self.col)

    def eof(self):
        return self.i >= len(self.source)
