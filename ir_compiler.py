from __future__ import annotations

from pyxcore.compiler.ast import *

class IRCompiler:
    def compile(self, program):
        return {
            "format": "pyx-ir",
            "version": 1,
            "body": [self.node(n) for n in program.body],
        }

    def node(self, n):
        if isinstance(n, Program):
            return {"type": "Program", "body": [self.node(x) for x in n.body]}
        if isinstance(n, ImportStmt):
            return {"type": "Import", "path": n.path}
        if isinstance(n, StructDecl):
            return {"type": "Struct", "name": n.name, "fields": n.fields}
        if isinstance(n, EnumDecl):
            return {"type": "Enum", "name": n.name, "variants": n.variants}
        if isinstance(n, FunctionDecl):
            return {"type": "Function", "name": n.name, "params": n.params, "param_types": n.param_types, "return_type": n.return_type, "body": [self.node(x) for x in n.body]}
        if isinstance(n, LetStmt):
            return {"type": "Let", "name": n.name, "type_name": n.type_name, "constant": n.constant, "value": self.node(n.value)}
        if isinstance(n, AssignStmt):
            return {"type": "Assign", "target": self.node(n.target), "value": self.node(n.value)}
        if isinstance(n, ReturnStmt):
            return {"type": "Return", "value": self.node(n.value)}
        if isinstance(n, IfStmt):
            return {"type": "If", "condition": self.node(n.condition), "then": [self.node(x) for x in n.then_body], "else": [self.node(x) for x in n.else_body]}
        if isinstance(n, WhileStmt):
            return {"type": "While", "condition": self.node(n.condition), "body": [self.node(x) for x in n.body]}
        if isinstance(n, ForStmt):
            return {"type": "For", "var": n.var, "iterable": self.node(n.iterable), "body": [self.node(x) for x in n.body]}
        if isinstance(n, TryCatchStmt):
            return {"type": "TryCatch", "try": [self.node(x) for x in n.try_body], "error": n.error_name, "catch": [self.node(x) for x in n.catch_body]}
        if isinstance(n, MatchStmt):
            return {"type": "Match", "value": self.node(n.value), "cases": [{"pattern": self.node(c.pattern), "body": [self.node(x) for x in c.body]} for c in n.cases], "default": [self.node(x) for x in n.default_body]}
        if isinstance(n, AssertStmt):
            return {"type": "Assert", "condition": self.node(n.condition), "message": self.node(n.message) if n.message else None}
        if isinstance(n, BreakStmt):
            return {"type": "Break"}
        if isinstance(n, ContinueStmt):
            return {"type": "Continue"}
        if isinstance(n, ExprStmt):
            return {"type": "ExprStmt", "expr": self.node(n.expr)}
        if isinstance(n, CallExpr):
            return {"type": "Call", "name": n.name, "args": [self.node(x) for x in n.args]}
        if isinstance(n, BinaryExpr):
            return {"type": "Binary", "op": n.op, "left": self.node(n.left), "right": self.node(n.right)}
        if isinstance(n, UnaryExpr):
            return {"type": "Unary", "op": n.op, "value": self.node(n.value)}
        if isinstance(n, LiteralExpr):
            return {"type": "Literal", "value": n.value}
        if isinstance(n, IdentifierExpr):
            return {"type": "Identifier", "name": n.name}
        if isinstance(n, ArrayExpr):
            return {"type": "Array", "values": [self.node(x) for x in n.values]}
        if isinstance(n, MapExpr):
            return {"type": "Map", "pairs": [{"key": k, "value": self.node(v)} for k, v in n.pairs]}
        if isinstance(n, IndexExpr):
            return {"type": "Index", "target": self.node(n.target), "index": self.node(n.index)}
        if isinstance(n, FieldExpr):
            return {"type": "Field", "target": self.node(n.target), "field": n.field}
        return {"type": type(n).__name__, "repr": repr(n)}
