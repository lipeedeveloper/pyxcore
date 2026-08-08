from .ast import *
from .errors import PyxSyntaxError
from .token import TokenKind

class Parser:
    def __init__(self, tokens, filename="<memory>"):
        self.tokens = tokens
        self.filename = filename
        self.i = 0

    def parse(self):
        body = []
        while not self.check(TokenKind.EOF):
            body.append(self.declaration())
        return Program(body)

    def declaration(self):
        if self.match(TokenKind.IMPORT):
            tok = self.consume(TokenKind.STRING, "esperado caminho string após import")
            self.optional(TokenKind.SEMICOLON)
            return ImportStmt(tok.value)
        if self.match(TokenKind.STRUCT):
            return self.struct_decl()
        if self.match(TokenKind.ENUM):
            return self.enum_decl()
        if self.match(TokenKind.FN):
            return self.function_decl()
        return self.statement()

    def parse_type(self):
        name = self.consume(TokenKind.IDENT, "esperado tipo").value
        if self.match(TokenKind.LT):
            inner = [self.parse_type()]
            while self.match(TokenKind.COMMA):
                inner.append(self.parse_type())
            self.consume(TokenKind.GT, "esperado '>' no tipo genérico")
            return f"{name}<" + ",".join(inner) + ">"
        return name

    def struct_decl(self):
        name = self.consume(TokenKind.IDENT, "esperado nome da struct").value
        self.consume(TokenKind.LBRACE, "esperado '{' na struct")
        fields = []
        while not self.check(TokenKind.RBRACE) and not self.check(TokenKind.EOF):
            fname = self.consume(TokenKind.IDENT, "esperado nome do campo").value
            self.consume(TokenKind.COLON, "esperado ':' no campo")
            ftype = self.parse_type()
            fields.append((fname, ftype))
            if self.check(TokenKind.COMMA, TokenKind.SEMICOLON):
                self.i += 1
        self.consume(TokenKind.RBRACE, "esperado '}' na struct")
        return StructDecl(name, fields)

    def enum_decl(self):
        name = self.consume(TokenKind.IDENT, "esperado nome do enum").value
        self.consume(TokenKind.LBRACE, "esperado '{' no enum")
        variants = []
        while not self.check(TokenKind.RBRACE) and not self.check(TokenKind.EOF):
            variants.append(self.consume(TokenKind.IDENT, "esperado variante do enum").value)
            if self.check(TokenKind.COMMA, TokenKind.SEMICOLON):
                self.i += 1
        self.consume(TokenKind.RBRACE, "esperado '}' no enum")
        return EnumDecl(name, variants)

    def function_decl(self):
        name = self.consume(TokenKind.IDENT, "esperado nome da função").value
        self.consume(TokenKind.LPAREN, "esperado '('")
        params, param_types = [], {}
        if not self.check(TokenKind.RPAREN):
            while True:
                pname = self.consume(TokenKind.IDENT, "esperado parâmetro").value
                params.append(pname)
                if self.match(TokenKind.COLON):
                    param_types[pname] = self.parse_type()
                if not self.match(TokenKind.COMMA):
                    break
        self.consume(TokenKind.RPAREN, "esperado ')'")
        return_type = None
        if self.match(TokenKind.COLON):
            return_type = self.parse_type()
        return FunctionDecl(name, params, param_types, return_type, self.block())

    def statement(self):
        if self.match(TokenKind.LET, TokenKind.CONST):
            constant = self.previous().kind == TokenKind.CONST
            name = self.consume(TokenKind.IDENT, "esperado nome da variável").value
            type_name = None
            if self.match(TokenKind.COLON):
                type_name = self.parse_type()
            self.consume(TokenKind.EQUAL, "esperado '='")
            value = self.expression()
            self.optional(TokenKind.SEMICOLON)
            return LetStmt(name, type_name, value, constant)

        if self.match(TokenKind.RETURN):
            value = self.expression()
            self.optional(TokenKind.SEMICOLON)
            return ReturnStmt(value)

        if self.match(TokenKind.BREAK):
            self.optional(TokenKind.SEMICOLON)
            return BreakStmt()

        if self.match(TokenKind.CONTINUE):
            self.optional(TokenKind.SEMICOLON)
            return ContinueStmt()

        if self.match(TokenKind.ASSERT):
            cond = self.expression()
            msg = None
            if self.match(TokenKind.COMMA):
                msg = self.expression()
            self.optional(TokenKind.SEMICOLON)
            return AssertStmt(cond, msg)

        if self.match(TokenKind.IF):
            cond = self.expression()
            then = self.block()
            els = self.block() if self.match(TokenKind.ELSE) else []
            return IfStmt(cond, then, els)

        if self.match(TokenKind.WHILE):
            return WhileStmt(self.expression(), self.block())

        if self.match(TokenKind.FOR):
            var = self.consume(TokenKind.IDENT, "esperado variável do for").value
            self.consume(TokenKind.IN, "esperado 'in' no for")
            return ForStmt(var, self.expression(), self.block())

        if self.match(TokenKind.TRY):
            try_body = self.block()
            self.consume(TokenKind.CATCH, "esperado catch após try")
            err = self.consume(TokenKind.IDENT, "esperado nome do erro no catch").value
            return TryCatchStmt(try_body, err, self.block())

        if self.match(TokenKind.MATCH):
            return self.match_stmt()

        expr = self.expression()
        if isinstance(expr, (IdentifierExpr, FieldExpr, IndexExpr)) and self.match(TokenKind.EQUAL):
            value = self.expression()
            self.optional(TokenKind.SEMICOLON)
            return AssignStmt(expr, value)

        self.optional(TokenKind.SEMICOLON)
        return ExprStmt(expr)

    def match_stmt(self):
        value = self.expression()
        self.consume(TokenKind.LBRACE, "esperado '{' após match")
        cases = []
        default_body = []
        while not self.check(TokenKind.RBRACE) and not self.check(TokenKind.EOF):
            if self.match(TokenKind.CASE):
                pattern = self.expression()
                cases.append(MatchCase(pattern, self.block()))
                continue
            if self.match(TokenKind.DEFAULT):
                default_body = self.block()
                continue
            raise self.error("esperado case ou default no match")
        self.consume(TokenKind.RBRACE, "esperado '}' após match")
        return MatchStmt(value, cases, default_body)

    def block(self):
        self.consume(TokenKind.LBRACE, "esperado '{'")
        body = []
        while not self.check(TokenKind.RBRACE) and not self.check(TokenKind.EOF):
            body.append(self.declaration())
        self.consume(TokenKind.RBRACE, "esperado '}'")
        return body

    def expression(self):
        return self.logic_or()

    def logic_or(self):
        e = self.logic_and()
        while self.match(TokenKind.OR):
            e = BinaryExpr(e, "||", self.logic_and())
        return e

    def logic_and(self):
        e = self.equality()
        while self.match(TokenKind.AND):
            e = BinaryExpr(e, "&&", self.equality())
        return e

    def equality(self):
        e = self.comparison()
        while self.match(TokenKind.EQEQ, TokenKind.NE):
            e = BinaryExpr(e, self.previous().value, self.comparison())
        return e

    def comparison(self):
        e = self.term()
        while self.match(TokenKind.GT, TokenKind.GTE, TokenKind.LT, TokenKind.LTE):
            e = BinaryExpr(e, self.previous().value, self.term())
        return e

    def term(self):
        e = self.factor()
        while self.match(TokenKind.PLUS, TokenKind.MINUS):
            e = BinaryExpr(e, self.previous().value, self.factor())
        return e

    def factor(self):
        e = self.unary()
        while self.match(TokenKind.STAR, TokenKind.SLASH, TokenKind.PERCENT):
            e = BinaryExpr(e, self.previous().value, self.unary())
        return e

    def unary(self):
        if self.match(TokenKind.MINUS):
            return UnaryExpr("-", self.unary())
        if self.match(TokenKind.BANG):
            return UnaryExpr("!", self.unary())
        return self.postfix()

    def postfix(self):
        e = self.primary()
        while True:
            if self.match(TokenKind.LPAREN):
                args = []
                if not self.check(TokenKind.RPAREN):
                    args.append(self.expression())
                    while self.match(TokenKind.COMMA):
                        args.append(self.expression())
                self.consume(TokenKind.RPAREN, "esperado ')'")
                if not isinstance(e, IdentifierExpr):
                    raise self.error("somente identificadores podem ser chamados")
                e = CallExpr(e.name, args)
                continue
            if self.match(TokenKind.LBRACKET):
                idx = self.expression()
                self.consume(TokenKind.RBRACKET, "esperado ']'")
                e = IndexExpr(e, idx)
                continue
            if self.match(TokenKind.DOT):
                field = self.consume(TokenKind.IDENT, "esperado campo após '.'").value
                e = FieldExpr(e, field)
                continue
            break
        return e

    def primary(self):
        if self.match(TokenKind.NUMBER, TokenKind.STRING):
            return LiteralExpr(self.previous().value)
        if self.match(TokenKind.TRUE):
            return LiteralExpr(True)
        if self.match(TokenKind.FALSE):
            return LiteralExpr(False)
        if self.match(TokenKind.NULL):
            return LiteralExpr(None)
        if self.match(TokenKind.IDENT):
            return IdentifierExpr(self.previous().value)
        if self.match(TokenKind.LBRACKET):
            values = []
            if not self.check(TokenKind.RBRACKET):
                values.append(self.expression())
                while self.match(TokenKind.COMMA):
                    values.append(self.expression())
            self.consume(TokenKind.RBRACKET, "esperado ']'")
            return ArrayExpr(values)
        if self.match(TokenKind.LBRACE):
            pairs = []
            if not self.check(TokenKind.RBRACE):
                pairs.append(self.map_pair())
                while self.match(TokenKind.COMMA):
                    pairs.append(self.map_pair())
            self.consume(TokenKind.RBRACE, "esperado '}'")
            return MapExpr(pairs)
        if self.match(TokenKind.LPAREN):
            e = self.expression()
            self.consume(TokenKind.RPAREN, "esperado ')'")
            return e
        raise self.error("expressão esperada")

    def map_pair(self):
        if self.match(TokenKind.STRING, TokenKind.NUMBER, TokenKind.IDENT):
            key = self.previous().value
        else:
            raise self.error("esperado chave de objeto")
        self.consume(TokenKind.COLON, "esperado ':' no objeto")
        value = self.expression()
        return (key, value)

    def match(self, *kinds):
        if self.check(*kinds):
            self.i += 1
            return True
        return False

    def check(self, *kinds):
        return self.peek().kind in kinds

    def consume(self, kind, message):
        if self.check(kind):
            tok = self.peek()
            self.i += 1
            return tok
        raise self.error(message)

    def optional(self, kind):
        if self.check(kind):
            self.i += 1

    def peek(self):
        return self.tokens[self.i]

    def previous(self):
        return self.tokens[self.i - 1]

    def error(self, message):
        tok = self.peek()
        return PyxSyntaxError(f"{self.filename}:{tok.pos.line}:{tok.pos.col}: {message}, veio {tok.kind.value}")
