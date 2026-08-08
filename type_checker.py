from .ast import *
from .errors import PyxSemanticError

BUILTIN_RETURNS = {
    "str": "str", "int": "int", "float": "float", "bool": "bool", "len": "int", "type": "str",
    "upper": "str", "lower": "str", "trim": "str", "join": "str", "replace": "str",
    "starts_with": "bool", "ends_with": "bool",
    "json_stringify": "str", "json_parse": "map<any,any>",
    "fs_read": "str", "fs_write": "bool", "fs_exists": "bool", "fs_delete": "bool", "path_join": "str",
    "sqrt": "float", "pow": "float", "abs": "number", "floor": "int", "ceil": "int", "round": "number",
    "sum": "number", "min": "unknown", "max": "unknown", "sort": "array<any>", "reverse": "array<any>",
    "range": "array<int>", "sql": "unknown", "db_query": "array<map<any,any>>", "db_exec": "bool",
    "keys": "array<any>", "values": "array<any>", "get": "unknown", "put": "map<any,any>", "merge": "map<any,any>",
    "contains": "bool", "regex_match": "bool", "regex_replace": "str", "sha256": "str",
    "csv_read": "array<map<str,str>>", "csv_write": "bool", "log_info": "bool", "log_error": "bool",
    "proc_run": "map<str,any>", "config_read": "map<str,str>", "config_write": "bool",
    "http_get": "str", "url_encode": "str", "path_dirname": "str", "path_basename": "str", "path_ext": "str",
    "list_dir": "array<str>", "toml_read": "map<str,str>", "toml_write": "bool", "yaml_read": "map<str,str>", "yaml_write": "bool", "assert_eq": "bool",
    "gc_alloc": "int", "gc_get": "unknown", "gc_set": "bool", "gc_add_root": "bool",
    "gc_remove_root": "bool", "gc_add_ref": "bool", "gc_collect": "int", "gc_stats": "map<str,int>",
"http_post": "str", "http_server_static": "map<str,any>", "task_run": "str", "task_done": "bool", "task_result": "unknown",
"thread_sleep": "bool", "socket_tcp_connect": "int", "socket_send": "bool", "socket_recv": "str", "socket_close": "bool",
"gzip_compress": "str", "gzip_decompress": "str", "serialize": "str", "deserialize": "unknown",
"log_debug": "bool", "log_warn": "bool", "assert_true": "bool", "assert_ne": "bool",
}
PRIMITIVES = {"int", "float", "str", "bool", "array", "map", "null", "number", "unknown", "any", "option", "union", "fn"}

def base_type(t):
    if not t:
        return t
    return t.split("<", 1)[0]

def inner_types(t):
    if not t or "<" not in t or not t.endswith(">"):
        return []
    body = t[t.index("<") + 1:-1]
    parts, cur, depth = [], "", 0
    for ch in body:
        if ch == "<":
            depth += 1
            cur += ch
        elif ch == ">":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            parts.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur.strip())
    return parts

class TypeEnv:
    def __init__(self, parent=None):
        self.parent = parent
        self.vars = {}
        self.constants = set()
        self.functions = {}
        self.function_params = {}
        self.structs = {}
        self.enums = {}

    def child(self):
        e = TypeEnv(self)
        e.functions = self.functions
        e.function_params = self.function_params
        e.structs = self.structs
        e.enums = self.enums
        return e

    def set(self, name, typ, constant=False):
        self.vars[name] = typ or "unknown"
        if constant:
            self.constants.add(name)

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.get(name)
        if name in self.enums:
            return name
        return None

    def is_const(self, name):
        if name in self.constants:
            return True
        if self.parent:
            return self.parent.is_const(name)
        return False

class TypeChecker:
    def check(self, program):
        env = TypeEnv()

        for n in program.body:
            if isinstance(n, StructDecl):
                env.structs[n.name] = dict(n.fields)
            if isinstance(n, EnumDecl):
                env.enums[n.name] = set(n.variants)

        for n in program.body:
            if isinstance(n, FunctionDecl):
                env.functions[n.name] = n.return_type or "unknown"
                env.function_params[n.name] = [n.param_types.get(p, "unknown") for p in n.params]

        for n in program.body:
            self.stmt(n, env, None, False)

    def compatible(self, expected, actual):
        if not expected or expected in ("any", "unknown") or actual in (None, "unknown"):
            return True
        if expected == actual:
            return True
        eb, ab = base_type(expected), base_type(actual)

        if eb == "option":
            inn = inner_types(expected)
            return actual == "null" or (inn and self.compatible(inn[0], actual))

        if eb == "union":
            return any(self.compatible(t, actual) for t in inner_types(expected))

        if expected == "float" and actual == "int":
            return True
        if expected == "number" and actual in ("int", "float", "number"):
            return True

        if eb in ("array", "map") and ab == eb:
            e_in, a_in = inner_types(expected), inner_types(actual)
            if not e_in or not a_in:
                return True
            if len(e_in) != len(a_in):
                return False
            return all(self.compatible(e, a) for e, a in zip(e_in, a_in))

        return False

    def assert_known_type(self, t, env, context):
        if not t:
            return
        b = base_type(t)
        if b in PRIMITIVES or b in env.structs or b in env.enums:
            for sub in inner_types(t):
                self.assert_known_type(sub, env, context)
            return
        raise PyxSemanticError(f"tipo desconhecido em {context}: {t}")

    def merge_types(self, types):
        types = [t for t in types if t and t != "unknown"]
        if not types:
            return "any"
        first = types[0]
        if all(t == first for t in types):
            return first
        if all(t in ("int", "float", "number") for t in types):
            return "number"
        return "any"

    def stmt(self, node, env, return_type, in_loop):
        if isinstance(node, ImportStmt):
            return
        if isinstance(node, EnumDecl):
            return
        if isinstance(node, StructDecl):
            for field, typ in node.fields:
                self.assert_known_type(typ, env, f"campo {node.name}.{field}")
            return
        if isinstance(node, FunctionDecl):
            if node.return_type:
                self.assert_known_type(node.return_type, env, f"retorno de {node.name}")
            local = env.child()
            for p in node.params:
                typ = node.param_types.get(p, "unknown")
                self.assert_known_type(typ, env, f"parâmetro {p}")
                local.set(p, typ)
            for s in node.body:
                self.stmt(s, local, node.return_type, False)
            return
        if isinstance(node, LetStmt):
            actual = self.expr(node.value, env)
            if node.type_name:
                self.assert_known_type(node.type_name, env, node.name)
                if not self.compatible(node.type_name, actual):
                    raise PyxSemanticError(f"tipo inválido em {node.name}: esperado {node.type_name}, veio {actual}")
            env.set(node.name, node.type_name or actual or "unknown", node.constant)
            return
        if isinstance(node, AssignStmt):
            actual = self.expr(node.value, env)
            expected = self.target_type(node.target, env)
            if isinstance(node.target, IdentifierExpr) and env.is_const(node.target.name):
                raise PyxSemanticError(f"não é possível alterar constante: {node.target.name}")
            if expected and not self.compatible(expected, actual):
                raise PyxSemanticError(f"atribuição inválida: esperado {expected}, veio {actual}")
            return
        if isinstance(node, ReturnStmt):
            actual = self.expr(node.value, env)
            if return_type and not self.compatible(return_type, actual):
                raise PyxSemanticError(f"retorno inválido: esperado {return_type}, veio {actual}")
            return
        if isinstance(node, BreakStmt):
            if not in_loop:
                raise PyxSemanticError("break só pode ser usado dentro de loop")
            return
        if isinstance(node, ContinueStmt):
            if not in_loop:
                raise PyxSemanticError("continue só pode ser usado dentro de loop")
            return
        if isinstance(node, AssertStmt):
            cond = self.expr(node.condition, env)
            if not self.compatible("bool", cond):
                raise PyxSemanticError(f"assert esperava bool, veio {cond}")
            if node.message:
                self.expr(node.message, env)
            return
        if isinstance(node, ExprStmt):
            self.expr(node.expr, env)
            return
        if isinstance(node, IfStmt):
            self.expr(node.condition, env)
            then_env = env.child()
            for s in node.then_body:
                self.stmt(s, then_env, return_type, in_loop)
            else_env = env.child()
            for s in node.else_body:
                self.stmt(s, else_env, return_type, in_loop)
            return
        if isinstance(node, WhileStmt):
            self.expr(node.condition, env)
            loop_env = env.child()
            for s in node.body:
                self.stmt(s, loop_env, return_type, True)
            return
        if isinstance(node, ForStmt):
            iterable_type = self.expr(node.iterable, env)
            child = env.child()
            item_type = "unknown"
            if base_type(iterable_type) == "array":
                inn = inner_types(iterable_type)
                if inn:
                    item_type = inn[0]
            child.set(node.var, item_type)
            for s in node.body:
                self.stmt(s, child, return_type, True)
            return
        if isinstance(node, TryCatchStmt):
            try_env = env.child()
            for s in node.try_body:
                self.stmt(s, try_env, return_type, in_loop)
            child = env.child()
            child.set(node.error_name, "str")
            for s in node.catch_body:
                self.stmt(s, child, return_type, in_loop)
            return
        if isinstance(node, MatchStmt):
            value_type = self.expr(node.value, env)
            seen_variants = set()
            for case in node.cases:
                pat_type = self.expr(case.pattern, env)
                if isinstance(case.pattern, FieldExpr) and isinstance(case.pattern.target, IdentifierExpr):
                    seen_variants.add(case.pattern.field)
                if not self.compatible(value_type, pat_type):
                    raise PyxSemanticError(f"case incompatível: match é {value_type}, case é {pat_type}")
                child = env.child()
                for s in case.body:
                    self.stmt(s, child, return_type, in_loop)

            if value_type in env.enums and not node.default_body:
                missing = set(env.enums[value_type]) - seen_variants
                if missing:
                    raise PyxSemanticError(f"match não exaustivo para {value_type}: faltando {', '.join(sorted(missing))}")

            child = env.child()
            for s in node.default_body:
                self.stmt(s, child, return_type, in_loop)
            return

    def target_type(self, node, env):
        if isinstance(node, IdentifierExpr):
            return env.get(node.name) or "unknown"
        if isinstance(node, FieldExpr):
            return self.expr(node, env)
        if isinstance(node, IndexExpr):
            target = self.expr(node.target, env)
            inn = inner_types(target)
            if base_type(target) == "array" and inn:
                return inn[0]
            if base_type(target) == "map" and len(inn) == 2:
                return inn[1]
            return "unknown"
        return "unknown"

    def expr(self, node, env):
        if isinstance(node, LiteralExpr):
            if node.value is None:
                return "null"
            if isinstance(node.value, bool):
                return "bool"
            if isinstance(node.value, int):
                return "int"
            if isinstance(node.value, float):
                return "float"
            if isinstance(node.value, str):
                return "str"
            return "unknown"

        if isinstance(node, IdentifierExpr):
            return env.get(node.name) or "unknown"

        if isinstance(node, ArrayExpr):
            types = [self.expr(v, env) for v in node.values]
            return f"array<{self.merge_types(types)}>"

        if isinstance(node, MapExpr):
            key_types = []
            val_types = []
            for key, value in node.pairs:
                if isinstance(key, str):
                    key_types.append("str")
                elif isinstance(key, int):
                    key_types.append("int")
                else:
                    key_types.append("unknown")
                val_types.append(self.expr(value, env))
            return f"map<{self.merge_types(key_types)},{self.merge_types(val_types)}>"

        if isinstance(node, IndexExpr):
            target_type = self.expr(node.target, env)
            self.expr(node.index, env)
            inn = inner_types(target_type)
            if base_type(target_type) == "array" and inn:
                return inn[0]
            if base_type(target_type) == "map" and len(inn) == 2:
                return inn[1]
            return "unknown"

        if isinstance(node, FieldExpr):
            target_type = self.expr(node.target, env)
            if target_type in env.enums:
                if node.field not in env.enums[target_type]:
                    raise PyxSemanticError(f"variante não existe em {target_type}: {node.field}")
                return target_type
            if target_type in env.structs:
                fields = env.structs[target_type]
                if node.field not in fields:
                    raise PyxSemanticError(f"campo não existe em {target_type}: {node.field}")
                return fields[node.field]
            return "unknown"

        if isinstance(node, UnaryExpr):
            return self.expr(node.value, env)

        if isinstance(node, BinaryExpr):
            lt, rt = self.expr(node.left, env), self.expr(node.right, env)

            if node.op in ("&&", "||"):
                if not self.compatible("bool", lt) or not self.compatible("bool", rt):
                    raise PyxSemanticError(f"operador {node.op} esperava bool e bool, veio {lt} e {rt}")
                return "bool"

            if node.op in (">", ">=", "<", "<="):
                if lt not in ("int", "float", "number", "unknown") or rt not in ("int", "float", "number", "unknown"):
                    raise PyxSemanticError(f"operador {node.op} esperava números, veio {lt} e {rt}")
                return "bool"

            if node.op in ("==", "!="):
                return "bool"

            if node.op == "+" and (lt == "str" or rt == "str"):
                return "str"

            if node.op in ("+", "-", "*", "/", "%"):
                if lt not in ("int", "float", "number", "unknown") or rt not in ("int", "float", "number", "unknown"):
                    raise PyxSemanticError(f"operador {node.op} esperava números, veio {lt} e {rt}")
                if lt == "float" or rt == "float" or node.op == "/":
                    return "float"
                if lt == "int" and rt == "int":
                    return "int"
                return "number"

            return "unknown"

        if isinstance(node, CallExpr):
            arg_types = [self.expr(a, env) for a in node.args]
            if node.name in env.structs:
                expected = list(env.structs[node.name].values())
                if len(expected) != len(arg_types):
                    raise PyxSemanticError(f"{node.name} esperava {len(expected)} argumentos, recebeu {len(arg_types)}")
                for i, (exp, act) in enumerate(zip(expected, arg_types), start=1):
                    if not self.compatible(exp, act):
                        raise PyxSemanticError(f"argumento {i} inválido em {node.name}: esperado {exp}, veio {act}")
                return node.name
            if node.name in env.function_params:
                expected = env.function_params[node.name]
                if len(expected) != len(arg_types):
                    raise PyxSemanticError(f"{node.name} esperava {len(expected)} argumentos, recebeu {len(arg_types)}")
                for i, (exp, act) in enumerate(zip(expected, arg_types), start=1):
                    if exp != "unknown" and not self.compatible(exp, act):
                        raise PyxSemanticError(f"argumento {i} inválido em {node.name}: esperado {exp}, veio {act}")
            return env.functions.get(node.name) or BUILTIN_RETURNS.get(node.name, "unknown")

        return "unknown"
