from __future__ import annotations

import json
from pathlib import Path

from pyxcore.compiler.errors import PyxRuntimeError
from pyxcore.compiler.modules import ModuleResolver
from pyxcore.compiler.pipeline import parse_and_analyze
from pyxcore.compiler.bytecode_compiler import BytecodeCompiler
from pyxcore.runtime.bytecode import BytecodeProgram, Instruction
from pyxcore.runtime.database.engine import db_exec, db_open, db_query, sql
from pyxcore.stdlib.core import stdlib

class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value

class BreakSignal(Exception):
    pass

class ContinueSignal(Exception):
    pass

class Env:
    def __init__(self, parent=None):
        self.parent = parent
        self.values = {}
        self.constants = set()

    def child(self):
        return Env(self)

    def define(self, name, value, constant=False):
        self.values[name] = value
        if constant:
            self.constants.add(name)

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise PyxRuntimeError(f"nome não definido: {name}")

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

class BytecodeFunction:
    def __init__(self, name, params, body, return_type=None, param_types=None):
        self.name = name
        self.params = list(params)
        self.body = [Instruction.from_json(i) for i in body]
        self.return_type = return_type
        self.param_types = param_types or {}

class BytecodeStruct:
    def __init__(self, name, fields):
        self.name = name
        self.fields = list(fields)

    def instantiate(self, args):
        if len(args) != len(self.fields):
            raise PyxRuntimeError(f"{self.name} esperava {len(self.fields)} argumentos, recebeu {len(args)}")
        obj = {"__type": self.name}
        for (field, _typ), value in zip(self.fields, args):
            obj[field] = value
        return obj

class BytecodeVM:
    def __init__(self, filename="<memory>", module_cache=None):
        self.filename = filename
        self.base_dir = Path(filename).parent if filename != "<memory>" else Path.cwd()
        self.stack = []
        self.globals = Env()
        self.module_cache = module_cache if module_cache is not None else set()
        self.import_stack = []

        for name, fn in stdlib().items():
            self.globals.define(name, fn, constant=True)
        self.globals.define("sql", sql, constant=True)
        self.globals.define("db_open", db_open, constant=True)
        self.globals.define("db_exec", db_exec, constant=True)
        self.globals.define("db_query", db_query, constant=True)

    def run(self, program: BytecodeProgram):
        self.exec_instructions(program.instructions, self.globals)

        try:
            main = self.globals.get("main")
            if isinstance(main, BytecodeFunction):
                return self.call_function(main, [])
        except PyxRuntimeError:
            pass
        return self.stack[-1] if self.stack else None

    def run_json(self, data):
        return self.run(BytecodeProgram.from_json(data))

    def exec_instructions(self, instructions, env):
        last = None
        for inst in instructions:
            if isinstance(inst, dict):
                inst = Instruction.from_json(inst)
            op, arg = inst.op, inst.arg

            if op == "HALT":
                return last

            if op == "PUSH":
                self.stack.append(arg)
                last = arg
                continue

            if op == "POP":
                last = self.stack.pop() if self.stack else None
                continue

            if op == "LOAD":
                value = env.get(arg)
                self.stack.append(value)
                last = value
                continue

            if op == "STORE":
                value = self.stack.pop()
                env.define(arg["name"], value, constant=bool(arg.get("constant")))
                last = value
                continue

            if op == "ASSIGN":
                value = self.stack.pop()
                env.assign(arg, value)
                last = value
                continue

            if op == "DEF_FUNC":
                env.define(arg["name"], BytecodeFunction(arg["name"], arg["params"], arg["body"], arg.get("return_type"), arg.get("param_types")), constant=True)
                continue

            if op == "DEF_STRUCT":
                env.define(arg["name"], BytecodeStruct(arg["name"], arg["fields"]), constant=True)
                continue

            if op == "DEF_ENUM":
                env.define(arg["name"], {"__type": "enum", "__name": arg["name"], **{v: f'{arg["name"]}.{v}' for v in arg["variants"]}}, constant=True)
                continue

            if op == "IMPORT":
                self.import_module(str(arg), env)
                continue

            if op == "BUILD_ARRAY":
                values = [self.stack.pop() for _ in range(arg)][::-1]
                self.stack.append(values)
                last = values
                continue

            if op == "BUILD_MAP":
                pairs = []
                for _ in range(arg):
                    value = self.stack.pop()
                    key = self.stack.pop()
                    pairs.append((key, value))
                obj = {k: v for k, v in reversed(pairs)}
                self.stack.append(obj)
                last = obj
                continue

            if op == "GET_INDEX":
                index = self.stack.pop()
                target = self.stack.pop()
                value = target[index]
                self.stack.append(value)
                last = value
                continue

            if op == "SET_INDEX":
                value = self.stack.pop()
                index = self.stack.pop()
                target = self.stack.pop()
                target[index] = value
                last = value
                continue

            if op == "GET_FIELD":
                target = self.stack.pop()
                if isinstance(target, dict) and arg in target:
                    value = target[arg]
                    self.stack.append(value)
                    last = value
                    continue
                raise PyxRuntimeError(f"campo não encontrado: {arg}")

            if op == "SET_FIELD":
                value = self.stack.pop()
                target = self.stack.pop()
                if not isinstance(target, dict):
                    raise PyxRuntimeError("campo só pode ser alterado em map/struct")
                target[arg] = value
                last = value
                continue

            if op == "UNARY":
                value = self.stack.pop()
                if arg == "-":
                    value = -value
                elif arg == "!":
                    value = not bool(value)
                else:
                    raise PyxRuntimeError(f"operador unário inválido: {arg}")
                self.stack.append(value)
                last = value
                continue

            if op == "BINARY":
                b = self.stack.pop()
                a = self.stack.pop()
                value = self.binary(arg, a, b)
                self.stack.append(value)
                last = value
                continue

            if op == "CALL":
                args = [self.stack.pop() for _ in range(arg["argc"])][::-1]
                callee = env.get(arg["name"])
                if isinstance(callee, BytecodeStruct):
                    value = callee.instantiate(args)
                elif isinstance(callee, BytecodeFunction):
                    value = self.call_function(callee, args)
                elif callable(callee):
                    value = callee(*args)
                else:
                    raise PyxRuntimeError(f"{arg['name']} não é chamável")
                self.stack.append(value)
                last = value
                continue

            if op == "RETURN":
                value = self.stack.pop() if self.stack else None
                raise ReturnSignal(value)

            if op == "IF":
                cond = self.eval_chunk(arg["condition"], env)
                branch = arg["then"] if bool(cond) else arg["else"]
                last = self.exec_instructions([Instruction.from_json(i) for i in branch], Env(env))
                continue

            if op == "WHILE":
                guard = 0
                while bool(self.eval_chunk(arg["condition"], env)):
                    guard += 1
                    if guard > 1_000_000:
                        raise PyxRuntimeError("loop excedeu limite de segurança")
                    try:
                        self.exec_instructions([Instruction.from_json(i) for i in arg["body"]], Env(env))
                    except ContinueSignal:
                        continue
                    except BreakSignal:
                        break
                continue

            if op == "FOR":
                iterable = self.eval_chunk(arg["iterable"], env)
                for item in iterable:
                    local = Env(env)
                    local.define(arg["var"], item)
                    try:
                        self.exec_instructions([Instruction.from_json(i) for i in arg["body"]], local)
                    except ContinueSignal:
                        continue
                    except BreakSignal:
                        break
                continue

            if op == "TRY_CATCH":
                try:
                    self.exec_instructions([Instruction.from_json(i) for i in arg["try"]], Env(env))
                except Exception as exc:
                    local = Env(env)
                    local.define(arg["error"], str(exc))
                    self.exec_instructions([Instruction.from_json(i) for i in arg["catch"]], local)
                continue

            if op == "MATCH":
                value = self.eval_chunk(arg["value"], env)
                matched = False
                for case in arg["cases"]:
                    pattern = self.eval_chunk(case["pattern"], env)
                    if value == pattern:
                        self.exec_instructions([Instruction.from_json(i) for i in case["body"]], Env(env))
                        matched = True
                        break
                if not matched:
                    self.exec_instructions([Instruction.from_json(i) for i in arg["default"]], Env(env))
                continue

            if op == "ASSERT":
                cond = self.eval_chunk(arg["condition"], env)
                if not bool(cond):
                    message = self.eval_chunk(arg["message"], env) if arg.get("message") else "assert falhou"
                    raise PyxRuntimeError(str(message))
                continue

            if op == "BREAK":
                raise BreakSignal()

            if op == "CONTINUE":
                raise ContinueSignal()

            raise PyxRuntimeError(f"instrução desconhecida: {op}")

        return last

    def eval_chunk(self, chunk, env):
        old_len = len(self.stack)
        self.exec_instructions([Instruction.from_json(i) for i in chunk], env)
        if len(self.stack) > old_len:
            return self.stack.pop()
        return None

    def call_function(self, fn: BytecodeFunction, args):
        if len(args) != len(fn.params):
            raise PyxRuntimeError(f"{fn.name} esperava {len(fn.params)} argumentos, recebeu {len(args)}")
        local = Env(self.globals)
        for name, value in zip(fn.params, args):
            local.define(name, value)
        try:
            self.exec_instructions(fn.body, local)
        except ReturnSignal as ret:
            return ret.value
        return None

    def import_module(self, import_path, env):
        try:
            path = ModuleResolver(self.base_dir).resolve(import_path)
        except Exception as exc:
            raise PyxRuntimeError(str(exc))

        if path in self.import_stack:
            chain = " -> ".join(str(p.name) for p in self.import_stack + [path])
            raise PyxRuntimeError(f"import circular detectado: {chain}")

        if path in self.module_cache:
            return

        self.import_stack.append(path)
        self.module_cache.add(path)

        old_base = self.base_dir
        self.base_dir = path.parent
        try:
            program = parse_and_analyze(path.read_text(encoding="utf-8"), str(path))
            bytecode = BytecodeCompiler().compile(program, str(path))
            self.exec_instructions(bytecode.instructions, self.globals)
        finally:
            self.base_dir = old_base
            self.import_stack.pop()

    def binary(self, op, a, b):
        if op == "+":
            return str(a) + str(b) if isinstance(a, str) or isinstance(b, str) else a + b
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
        raise PyxRuntimeError(f"operador inválido: {op}")
