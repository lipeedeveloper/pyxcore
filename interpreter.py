from __future__ import annotations
from pathlib import Path
from pyxcore.compiler.ast import *
from pyxcore.compiler.errors import PyxRuntimeError
from pyxcore.compiler.pipeline import parse_and_analyze
from pyxcore.compiler.modules import ModuleResolver, ModuleResolutionError
from pyxcore.runtime.database.engine import db_exec, db_open, db_query, sql
from pyxcore.stdlib.core import stdlib

class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value

class BreakSignal(Exception):
    pass

class ContinueSignal(Exception):
    pass

class Environment:
    def __init__(self, parent=None):
        self.parent = parent
        self.values = {}
        self.constants = set()

    def define(self, name, value, constant=False):
        self.values[name] = value
        if constant:
            self.constants.add(name)

    def assign(self, name, value):
        if name in self.values:
            if name in self.constants:
                raise PyxRuntimeError(f"não é possível alterar constante: {name}")
            self.values[name] = value
            return
        if self.parent:
            self.parent.assign(name, value)
            return
        raise PyxRuntimeError(f"variável não definida: {name}")

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise PyxRuntimeError(f"nome não definido: {name}")

class Interpreter:
    def __init__(self, filename="<memory>", module_cache=None):
        self.filename = filename
        self.base_dir = Path(filename).parent if filename != "<memory>" else Path.cwd()
        self.module_cache = module_cache if module_cache is not None else set()
        self.globals = Environment()
        for name, fn in stdlib().items():
            self.globals.define(name, fn)
        self.globals.define("sql", sql)
        self.globals.define("db_open", db_open)
        self.globals.define("db_exec", db_exec)
        self.globals.define("db_query", db_query)

    def run(self, program):
        for n in program.body:
            if isinstance(n, (FunctionDecl, StructDecl, EnumDecl)):
                self.execute(n, self.globals)

        for n in program.body:
            if isinstance(n, ImportStmt):
                self.execute(n, self.globals)

        try:
            main = self.globals.get("main")
            if isinstance(main, FunctionDecl):
                return self.call_function(main, [])
        except PyxRuntimeError:
            pass

        result = None
        for n in program.body:
            if not isinstance(n, (FunctionDecl, StructDecl, EnumDecl, ImportStmt)):
                result = self.execute(n, self.globals)
        return result

    def execute(self, n, env):
        if isinstance(n, ImportStmt):
            try:
                path = ModuleResolver(self.base_dir).resolve(n.path)
            except Exception as exc:
                raise PyxRuntimeError(str(exc))

            if not hasattr(self, "import_stack"):
                self.import_stack = []

            if path in self.import_stack:
                chain = " -> ".join(str(p.name) for p in self.import_stack + [path])
                raise PyxRuntimeError(f"import circular detectado: {chain}")

            if path in self.module_cache:
                return None

            self.import_stack.append(path)
            self.module_cache.add(path)

            program = parse_and_analyze(path.read_text(encoding="utf-8"), str(path))
            saved_base = self.base_dir
            self.base_dir = path.parent
            try:
                for item in program.body:
                    if isinstance(item, (FunctionDecl, StructDecl, EnumDecl)):
                        self.execute(item, self.globals)
                for item in program.body:
                    if not isinstance(item, (FunctionDecl, StructDecl, EnumDecl)):
                        self.execute(item, self.globals)
            finally:
                self.base_dir = saved_base
                self.import_stack.pop()
            return None

        if isinstance(n, FunctionDecl):
            env.define(n.name, n)
            return None

        if isinstance(n, StructDecl):
            env.define(n.name, n)
            return None

        if isinstance(n, EnumDecl):
            env.define(n.name, {"__type": "enum", "__name": n.name, **{v: f"{n.name}.{v}" for v in n.variants}}, constant=True)
            return None

        if isinstance(n, LetStmt):
            env.define(n.name, self.evaluate(n.value, env), n.constant)
            return None

        if isinstance(n, AssignStmt):
            self.assign_target(n.target, self.evaluate(n.value, env), env)
            return None

        if isinstance(n, ReturnStmt):
            raise ReturnSignal(self.evaluate(n.value, env))

        if isinstance(n, BreakStmt):
            raise BreakSignal()

        if isinstance(n, ContinueStmt):
            raise ContinueSignal()

        if isinstance(n, AssertStmt):
            if not self.truthy(self.evaluate(n.condition, env)):
                msg = self.evaluate(n.message, env) if n.message else "assert falhou"
                raise PyxRuntimeError(str(msg))
            return None

        if isinstance(n, ExprStmt):
            return self.evaluate(n.expr, env)

        if isinstance(n, IfStmt):
            body = n.then_body if self.truthy(self.evaluate(n.condition, env)) else n.else_body
            local = Environment(env)
            for stmt in body:
                self.execute(stmt, local)
            return None

        if isinstance(n, WhileStmt):
            guard = 0
            while self.truthy(self.evaluate(n.condition, env)):
                guard += 1
                if guard > 1_000_000:
                    raise PyxRuntimeError("loop excedeu limite de segurança")
                local = Environment(env)
                try:
                    for stmt in n.body:
                        self.execute(stmt, local)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
            return None

        if isinstance(n, ForStmt):
            for item in self.evaluate(n.iterable, env):
                local = Environment(env)
                local.define(n.var, item)
                try:
                    for stmt in n.body:
                        self.execute(stmt, local)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
            return None

        if isinstance(n, TryCatchStmt):
            try:
                local = Environment(env)
                for stmt in n.try_body:
                    self.execute(stmt, local)
            except Exception as exc:
                catch = Environment(env)
                catch.define(n.error_name, str(exc))
                for stmt in n.catch_body:
                    self.execute(stmt, catch)
            return None

        if isinstance(n, MatchStmt):
            value = self.evaluate(n.value, env)
            for case in n.cases:
                if value == self.evaluate(case.pattern, env):
                    local = Environment(env)
                    for stmt in case.body:
                        self.execute(stmt, local)
                    return None
            local = Environment(env)
            for stmt in n.default_body:
                self.execute(stmt, local)
            return None

        raise PyxRuntimeError(f"statement não suportado: {n}")

    def assign_target(self, target, value, env):
        if isinstance(target, IdentifierExpr):
            env.assign(target.name, value)
            return
        if isinstance(target, FieldExpr):
            obj = self.evaluate(target.target, env)
            if isinstance(obj, dict):
                obj[target.field] = value
                return
            raise PyxRuntimeError("acesso de campo só funciona em structs/mapas")
        if isinstance(target, IndexExpr):
            obj = self.evaluate(target.target, env)
            idx = self.evaluate(target.index, env)
            obj[idx] = value
            return
        raise PyxRuntimeError("alvo de atribuição inválido")

    def evaluate(self, n, env):
        if isinstance(n, LiteralExpr):
            return n.value
        if isinstance(n, IdentifierExpr):
            return env.get(n.name)
        if isinstance(n, ArrayExpr):
            return [self.evaluate(x, env) for x in n.values]
        if isinstance(n, MapExpr):
            return {key: self.evaluate(value, env) for key, value in n.pairs}
        if isinstance(n, IndexExpr):
            return self.evaluate(n.target, env)[self.evaluate(n.index, env)]
        if isinstance(n, FieldExpr):
            target = self.evaluate(n.target, env)
            if isinstance(target, dict):
                if n.field in target:
                    return target[n.field]
                raise PyxRuntimeError(f"campo não encontrado: {n.field}")
            raise PyxRuntimeError("acesso de campo só funciona em structs/mapas/enums")
        if isinstance(n, UnaryExpr):
            v = self.evaluate(n.value, env)
            if n.op == "-":
                return -v
            if n.op == "!":
                return not self.truthy(v)
            raise PyxRuntimeError(f"operador unário não suportado: {n.op}")
        if isinstance(n, BinaryExpr):
            if n.op == "&&":
                return self.truthy(self.evaluate(n.left, env)) and self.truthy(self.evaluate(n.right, env))
            if n.op == "||":
                return self.truthy(self.evaluate(n.left, env)) or self.truthy(self.evaluate(n.right, env))
            return self.binary(n.op, self.evaluate(n.left, env), self.evaluate(n.right, env))
        if isinstance(n, CallExpr):
            callee = env.get(n.name)
            args = [self.evaluate(a, env) for a in n.args]
            if isinstance(callee, StructDecl):
                return self.instantiate_struct(callee, args)
            if isinstance(callee, FunctionDecl):
                return self.call_function(callee, args)
            if callable(callee):
                return callee(*args)
            raise PyxRuntimeError(f"{n.name} não é chamável")
        raise PyxRuntimeError(f"expressão não suportada: {n}")

    def instantiate_struct(self, struct, args):
        if len(args) != len(struct.fields):
            raise PyxRuntimeError(f"{struct.name} esperava {len(struct.fields)} argumentos, recebeu {len(args)}")
        obj = {"__type": struct.name}
        for (field, _type), value in zip(struct.fields, args):
            obj[field] = value
        return obj

    def call_function(self, fn, args):
        if len(args) != len(fn.params):
            raise PyxRuntimeError(f"{fn.name} esperava {len(fn.params)} argumentos, recebeu {len(args)}")
        env = Environment(self.globals)
        for name, value in zip(fn.params, args):
            env.define(name, value)
        try:
            for stmt in fn.body:
                self.execute(stmt, env)
        except ReturnSignal as ret:
            return ret.value
        return None

    def binary(self, op, a, b):
        if op == "+":
            return str(a) + str(b) if isinstance(a, str) or isinstance(b, str) else a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return a / b
        if op == "%":
            return a % b
        if op == "==":
            return a == b
        if op == "!=":
            return a != b
        if op == ">":
            return a > b
        if op == ">=":
            return a >= b
        if op == "<":
            return a < b
        if op == "<=":
            return a <= b
        raise PyxRuntimeError(f"operador não suportado: {op}")

    def truthy(self, value):
        return bool(value)
