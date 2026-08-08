from dataclasses import dataclass
from enum import Enum

class TokenKind(str, Enum):
    EOF = "EOF"
    IDENT = "IDENT"
    NUMBER = "NUMBER"
    STRING = "STRING"

    FN = "FN"
    STRUCT = "STRUCT"
    ENUM = "ENUM"
    LET = "LET"
    CONST = "CONST"
    RETURN = "RETURN"
    IF = "IF"
    ELSE = "ELSE"
    WHILE = "WHILE"
    FOR = "FOR"
    IN = "IN"
    BREAK = "BREAK"
    CONTINUE = "CONTINUE"
    TRY = "TRY"
    CATCH = "CATCH"
    MATCH = "MATCH"
    CASE = "CASE"
    DEFAULT = "DEFAULT"
    ASSERT = "ASSERT"
    IMPORT = "IMPORT"
    TRUE = "TRUE"
    FALSE = "FALSE"
    NULL = "NULL"

    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    LBRACKET = "LBRACKET"
    RBRACKET = "RBRACKET"
    COMMA = "COMMA"
    SEMICOLON = "SEMICOLON"
    COLON = "COLON"
    DOT = "DOT"

    PLUS = "PLUS"
    MINUS = "MINUS"
    STAR = "STAR"
    SLASH = "SLASH"
    PERCENT = "PERCENT"

    EQUAL = "EQUAL"
    EQEQ = "EQEQ"
    NE = "NE"
    GT = "GT"
    GTE = "GTE"
    LT = "LT"
    LTE = "LTE"
    BANG = "BANG"
    AND = "AND"
    OR = "OR"

KEYWORDS = {
    "fn": TokenKind.FN,
    "struct": TokenKind.STRUCT,
    "enum": TokenKind.ENUM,
    "let": TokenKind.LET,
    "const": TokenKind.CONST,
    "return": TokenKind.RETURN,
    "if": TokenKind.IF,
    "else": TokenKind.ELSE,
    "while": TokenKind.WHILE,
    "for": TokenKind.FOR,
    "in": TokenKind.IN,
    "break": TokenKind.BREAK,
    "continue": TokenKind.CONTINUE,
    "try": TokenKind.TRY,
    "catch": TokenKind.CATCH,
    "match": TokenKind.MATCH,
    "case": TokenKind.CASE,
    "default": TokenKind.DEFAULT,
    "assert": TokenKind.ASSERT,
    "import": TokenKind.IMPORT,
    "true": TokenKind.TRUE,
    "false": TokenKind.FALSE,
    "null": TokenKind.NULL,
}

@dataclass(frozen=True)
class SourcePos:
    line: int
    col: int

@dataclass(frozen=True)
class Token:
    kind: TokenKind
    value: object
    pos: SourcePos

    def __repr__(self):
        return f"Token({self.kind.value}, {self.value!r}, {self.pos.line}:{self.pos.col})"
