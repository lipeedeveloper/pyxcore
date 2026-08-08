from __future__ import annotations

from copy import deepcopy
from pyxcore.compiler.ast import *
from pyxcore.compiler.errors import PyxSemanticError

class OptimizationReport:
    def __init__(self):
        self.constant_folds = 0
        self.dead_code_removed = 0
        self.inline_candidates = []

    def to_dict(self):
        return {
            "constant_folds": self.constant_folds,
            "dead_code_removed": self.dead_code_removed,
            "inline_candidates": self.inline_candidates,
        }

class Optimizer:
    def __init__(self):
        self.report = OptimizationReport()

    def optimize(self, program: Program) -> Program:
        program = deepcopy(program)
        program.body = self.optimize_block(program.body)
        self.find_inline_candidates(program)
        return program

    def optimize_block(self, body):
        out = []
        unreachable = False

        for stmt in body:
            if unreachable:
                self.report.dead_code_removed += 1
                continue

            optimized = self.stmt(stmt)
            out.append(optimized)

            if isinstance(optimized, (ReturnStmt, BreakStmt, ContinueStmt)):
                unreachable = True

        return out

    def stmt(self, node):
        if isinstance(node, FunctionDecl):
            node.body = self.optimize_block(node.body)
            return node
        if isinstance(node, LetStmt):
            node.value = self.expr(node.value)
            return node
        if isinstance(node, AssignStmt):
            node.value = self.expr(node.value)
            return node
        if isinstance(node, ReturnStmt):
            node.value = self.expr(node.value)
            return node
        if isinstance(node, ExprStmt):
            node.expr = self.expr(node.expr)
            return node
        if isinstance(node, AssertStmt):
            node.condition = self.expr(node.condition)
            if node.message:
                node.message = self.expr(node.message)
            return node
        if isinstance(node, IfStmt):
            node.condition = self.expr(node.condition)
            node.then_body = self.optimize_block(node.then_body)
            node.else_body = self.optimize_block(node.else_body)
            if isinstance(node.condition, LiteralExpr):
                self.report.constant_folds += 1
                return Program(node.then_body if node.condition.value else node.else_body)
            return node
        if isinstance(node, WhileStmt):
            node.condition = self.expr(node.condition)
            node.body = self.optimize_block(node.body)
            if isinstance(node.condition, LiteralExpr) and node.condition.value is False:
                self.report.dead_code_removed += len(node.body) + 1
                return Program([])
            return node
        if isinstance(node, ForStmt):
            node.iterable = self.expr(node.iterable)
            node.body = self.optimize_block(node.body)
            return node
        if isinstance(node, TryCatchStmt):
            node.try_body = self.optimize_block(node.try_body)
            node.catch_body = self.optimize_block(node.catch_body)
            return node
        if isinstance(node, MatchStmt):
            node.value = self.expr(node.value)
            for c in node.cases:
                c.pattern = self.expr(c.pattern)
                c.body = self.optimize_block(c.body)
            node.default_body = self.optimize_block(node.default_body)
            return node
        return node

    def expr(self, node):
        if isinstance(node, BinaryExpr):
            node.left = self.expr(node.left)
            node.right = self.expr(node.right)
            if isinstance(node.left, LiteralExpr) and isinstance(node.right, LiteralExpr):
                if node.op in ("/", "%") and node.right.value == 0:
                    raise PyxSemanticError("divisão por zero em expressão constante")
                try:
                    value = self.eval_binary(node.op, node.left.value, node.right.value)
                    self.report.constant_folds += 1
                    return LiteralExpr(value)
                except PyxSemanticError:
                    raise
                except Exception:
                    return node
            return node
        if isinstance(node, UnaryExpr):
            node.value = self.expr(node.value)
            if isinstance(node.value, LiteralExpr):
                try:
                    self.report.constant_folds += 1
                    if node.op == "-":
                        return LiteralExpr(-node.value.value)
                    if node.op == "!":
                        return LiteralExpr(not bool(node.value.value))
                except Exception:
                    return node
            return node
        if isinstance(node, ArrayExpr):
            node.values = [self.expr(x) for x in node.values]
            return node
        if isinstance(node, MapExpr):
            node.pairs = [(k, self.expr(v)) for k, v in node.pairs]
            return node
        if isinstance(node, IndexExpr):
            node.target = self.expr(node.target)
            node.index = self.expr(node.index)
            return node
        if isinstance(node, FieldExpr):
            node.target = self.expr(node.target)
            return node
        if isinstance(node, CallExpr):
            node.args = [self.expr(x) for x in node.args]
            return node
        return node

    def eval_binary(self, op, a, b):
        if op == "+": return str(a) + str(b) if isinstance(a, str) or isinstance(b, str) else a + b
        if op == "-": return a - b
        if op == "*": return a * b
        if op == "/": return a / b
        if op == "%": return a % b
        if op == "==": return a == b
        if op == "!=": return a != b
        if op == ">": return a > b
        if op == ">=": return a >= b
        if op == "<": return a < b
        if op == "<=": return a <= b
        if op == "&&": return bool(a) and bool(b)
        if op == "||": return bool(a) or bool(b)
        raise ValueError(op)

    def find_inline_candidates(self, program):
        for node in program.body:
            if isinstance(node, FunctionDecl):
                simple = len(node.body) <= 2 and any(isinstance(x, ReturnStmt) for x in node.body)
                if simple:
                    self.report.inline_candidates.append(node.name)
