from __future__ import annotations

from pyxcore.compiler.ast import *
from pyxcore.runtime.bytecode import BytecodeProgram, Instruction

class BytecodeCompiler:
    """
    Compilador de bytecode completo do core PyxCore.

    O formato é uma VM de instruções com chunks aninhados para blocos,
    funções, if/while/for/try/match. Isso permite executar o core completo
    sem depender do interpretador de AST.
    """

    def compile(self, program, source="<memory>"):
        bc = BytecodeProgram(source=source)
        for node in program.body:
            self.stmt(node, bc)
        bc.emit("HALT")
        return bc

    def chunk(self, statements):
        out = []
        tmp = BytecodeProgram()
        for stmt in statements:
            self.stmt(stmt, tmp)
        return [i.to_json() for i in tmp.instructions]

    def expr_chunk(self, expr):
        tmp = BytecodeProgram()
        self.expr(expr, tmp)
        return [i.to_json() for i in tmp.instructions]

    def stmt(self, node, bc: BytecodeProgram):
        if isinstance(node, ImportStmt):
            bc.emit("IMPORT", node.path)
            return

        if isinstance(node, StructDecl):
            bc.emit("DEF_STRUCT", {"name": node.name, "fields": node.fields})
            return

        if isinstance(node, EnumDecl):
            bc.emit("DEF_ENUM", {"name": node.name, "variants": node.variants})
            return

        if isinstance(node, FunctionDecl):
            bc.emit("DEF_FUNC", {
                "name": node.name,
                "params": node.params,
                "param_types": node.param_types,
                "return_type": node.return_type,
                "body": self.chunk(node.body),
            })
            return

        if isinstance(node, LetStmt):
            self.expr(node.value, bc)
            bc.emit("STORE", {"name": node.name, "constant": node.constant, "type": node.type_name})
            return

        if isinstance(node, AssignStmt):
            if isinstance(node.target, IdentifierExpr):
                self.expr(node.value, bc)
                bc.emit("ASSIGN", node.target.name)
                return
            if isinstance(node.target, FieldExpr):
                self.expr(node.target.target, bc)
                self.expr(node.value, bc)
                bc.emit("SET_FIELD", node.target.field)
                return
            if isinstance(node.target, IndexExpr):
                self.expr(node.target.target, bc)
                self.expr(node.target.index, bc)
                self.expr(node.value, bc)
                bc.emit("SET_INDEX")
                return

        if isinstance(node, ReturnStmt):
            self.expr(node.value, bc)
            bc.emit("RETURN")
            return

        if isinstance(node, IfStmt):
            bc.emit("IF", {
                "condition": self.expr_chunk(node.condition),
                "then": self.chunk(node.then_body),
                "else": self.chunk(node.else_body),
            })
            return

        if isinstance(node, WhileStmt):
            bc.emit("WHILE", {
                "condition": self.expr_chunk(node.condition),
                "body": self.chunk(node.body),
            })
            return

        if isinstance(node, ForStmt):
            bc.emit("FOR", {
                "var": node.var,
                "iterable": self.expr_chunk(node.iterable),
                "body": self.chunk(node.body),
            })
            return

        if isinstance(node, TryCatchStmt):
            bc.emit("TRY_CATCH", {
                "try": self.chunk(node.try_body),
                "error": node.error_name,
                "catch": self.chunk(node.catch_body),
            })
            return

        if isinstance(node, MatchStmt):
            bc.emit("MATCH", {
                "value": self.expr_chunk(node.value),
                "cases": [
                    {"pattern": self.expr_chunk(c.pattern), "body": self.chunk(c.body)}
                    for c in node.cases
                ],
                "default": self.chunk(node.default_body),
            })
            return

        if isinstance(node, AssertStmt):
            bc.emit("ASSERT", {
                "condition": self.expr_chunk(node.condition),
                "message": self.expr_chunk(node.message) if node.message else None,
            })
            return

        if isinstance(node, BreakStmt):
            bc.emit("BREAK")
            return

        if isinstance(node, ContinueStmt):
            bc.emit("CONTINUE")
            return

        if isinstance(node, ExprStmt):
            self.expr(node.expr, bc)
            bc.emit("POP")
            return

        raise TypeError(f"bytecode não suporta statement: {type(node).__name__}")

    def expr(self, node, bc: BytecodeProgram):
        if isinstance(node, LiteralExpr):
            bc.emit("PUSH", node.value)
            return
        if isinstance(node, IdentifierExpr):
            bc.emit("LOAD", node.name)
            return
        if isinstance(node, ArrayExpr):
            for v in node.values:
                self.expr(v, bc)
            bc.emit("BUILD_ARRAY", len(node.values))
            return
        if isinstance(node, MapExpr):
            for key, value in node.pairs:
                bc.emit("PUSH", key)
                self.expr(value, bc)
            bc.emit("BUILD_MAP", len(node.pairs))
            return
        if isinstance(node, IndexExpr):
            self.expr(node.target, bc)
            self.expr(node.index, bc)
            bc.emit("GET_INDEX")
            return
        if isinstance(node, FieldExpr):
            self.expr(node.target, bc)
            bc.emit("GET_FIELD", node.field)
            return
        if isinstance(node, UnaryExpr):
            self.expr(node.value, bc)
            bc.emit("UNARY", node.op)
            return
        if isinstance(node, BinaryExpr):
            self.expr(node.left, bc)
            self.expr(node.right, bc)
            bc.emit("BINARY", node.op)
            return
        if isinstance(node, CallExpr):
            for arg in node.args:
                self.expr(arg, bc)
            bc.emit("CALL", {"name": node.name, "argc": len(node.args)})
            return
        raise TypeError(f"bytecode não suporta expressão: {type(node).__name__}")
