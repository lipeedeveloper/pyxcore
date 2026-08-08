from .ast import *
from .errors import PyxSemanticError

BUILTINS = {
    "print", "println", "len", "str", "int", "float", "bool", "type", "range",
    "push", "pop", "first", "last", "contains", "keys", "values", "get", "put", "merge",
    "upper", "lower", "trim", "split", "join", "replace", "starts_with", "ends_with",
    "json_stringify", "json_parse", "fs_read", "fs_write", "fs_exists", "fs_delete",
    "path_join", "env", "clock", "now", "date_now", "randint", "system_info",
    "sqrt", "pow", "abs", "floor", "ceil", "round", "sum", "min", "max", "sort", "reverse",
    "regex_match", "regex_replace", "sha256",
    "csv_read", "csv_write", "log_info", "log_error", "proc_run", "config_read", "config_write",
    "http_get",
    "url_encode",
    "path_dirname",
    "path_basename",
    "path_ext",
    "list_dir",
    "toml_read",
    "toml_write",
    "yaml_read",
    "yaml_write",
    "assert_eq",
    "gc_alloc", "gc_get", "gc_set", "gc_add_root", "gc_remove_root", "gc_add_ref", "gc_collect", "gc_stats",
    "http_post",
    "http_server_static",
    "task_run",
    "task_done",
    "task_result",
    "thread_sleep",
    "socket_tcp_connect",
    "socket_send",
    "socket_recv",
    "socket_close",
    "gzip_compress",
    "gzip_decompress",
    "serialize",
    "deserialize",
    "log_debug",
    "log_warn",
    "assert_true",
    "assert_ne",
    "sql", "db_open", "db_exec", "db_query"
}

class Scope:
    def __init__(self, parent=None):
        self.parent = parent
        self.names = set()
        self.constants = set()

    def define(self, name, constant=False):
        self.names.add(name)
        if constant:
            self.constants.add(name)

    def has_local(self, name):
        return name in self.names

    def resolve(self, name):
        return name in self.names or (self.parent and self.parent.resolve(name))

    def is_constant(self, name):
        return name in self.constants or (self.parent and self.parent.is_constant(name))

class SemanticAnalyzer:
    def analyze(self, program):
        s = Scope()
        for b in BUILTINS:
            s.define(b)

        for n in program.body:
            if isinstance(n, (FunctionDecl, StructDecl, EnumDecl)):
                if s.has_local(n.name):
                    raise PyxSemanticError(f"símbolo já definido: {n.name}")
                s.define(n.name)

        for n in program.body:
            self.stmt(n, s, False, False)

    def stmt(self, n, s, in_fn, in_loop):
        if isinstance(n, (ImportStmt, StructDecl, EnumDecl)):
            return
        if isinstance(n, FunctionDecl):
            fs = Scope(s)
            for p in n.params:
                if fs.has_local(p):
                    raise PyxSemanticError(f"parâmetro duplicado: {p}")
                fs.define(p)
            for x in n.body:
                self.stmt(x, fs, True, False)
            return
        if isinstance(n, LetStmt):
            if s.has_local(n.name):
                raise PyxSemanticError(f"variável já definida: {n.name}")
            self.expr(n.value, s)
            s.define(n.name, n.constant)
            return
        if isinstance(n, AssignStmt):
            if isinstance(n.target, IdentifierExpr):
                if not s.resolve(n.target.name):
                    raise PyxSemanticError(f"variável não definida: {n.target.name}")
                if s.is_constant(n.target.name):
                    raise PyxSemanticError(f"não é possível alterar constante: {n.target.name}")
            else:
                self.expr(n.target, s)
            self.expr(n.value, s)
            return
        if isinstance(n, ReturnStmt):
            if not in_fn:
                raise PyxSemanticError("return só pode ser usado dentro de função")
            self.expr(n.value, s)
            return
        if isinstance(n, BreakStmt):
            if not in_loop:
                raise PyxSemanticError("break só pode ser usado dentro de loop")
            return
        if isinstance(n, ContinueStmt):
            if not in_loop:
                raise PyxSemanticError("continue só pode ser usado dentro de loop")
            return
        if isinstance(n, AssertStmt):
            self.expr(n.condition, s)
            if n.message:
                self.expr(n.message, s)
            return
        if isinstance(n, ExprStmt):
            self.expr(n.expr, s)
            return
        if isinstance(n, IfStmt):
            self.expr(n.condition, s)
            then_scope = Scope(s)
            for x in n.then_body:
                self.stmt(x, then_scope, in_fn, in_loop)
            else_scope = Scope(s)
            for x in n.else_body:
                self.stmt(x, else_scope, in_fn, in_loop)
            return
        if isinstance(n, WhileStmt):
            self.expr(n.condition, s)
            loop = Scope(s)
            for x in n.body:
                self.stmt(x, loop, in_fn, True)
            return
        if isinstance(n, ForStmt):
            self.expr(n.iterable, s)
            loop = Scope(s)
            loop.define(n.var)
            for x in n.body:
                self.stmt(x, loop, in_fn, True)
            return
        if isinstance(n, TryCatchStmt):
            try_scope = Scope(s)
            for x in n.try_body:
                self.stmt(x, try_scope, in_fn, in_loop)
            cs = Scope(s)
            cs.define(n.error_name)
            for x in n.catch_body:
                self.stmt(x, cs, in_fn, in_loop)
            return
        if isinstance(n, MatchStmt):
            self.expr(n.value, s)
            for c in n.cases:
                self.expr(c.pattern, s)
                cs = Scope(s)
                for x in c.body:
                    self.stmt(x, cs, in_fn, in_loop)
            ds = Scope(s)
            for x in n.default_body:
                self.stmt(x, ds, in_fn, in_loop)
            return
        raise PyxSemanticError(f"statement desconhecido: {n}")

    def expr(self, n, s):
        if isinstance(n, LiteralExpr):
            return
        if isinstance(n, IdentifierExpr):
            if not s.resolve(n.name):
                raise PyxSemanticError(f"nome não definido: {n.name}")
            return
        if isinstance(n, ArrayExpr):
            for v in n.values:
                self.expr(v, s)
            return
        if isinstance(n, MapExpr):
            for _, v in n.pairs:
                self.expr(v, s)
            return
        if isinstance(n, IndexExpr):
            self.expr(n.target, s)
            self.expr(n.index, s)
            return
        if isinstance(n, FieldExpr):
            self.expr(n.target, s)
            return
        if isinstance(n, UnaryExpr):
            self.expr(n.value, s)
            return
        if isinstance(n, BinaryExpr):
            self.expr(n.left, s)
            self.expr(n.right, s)
            return
        if isinstance(n, CallExpr):
            for a in n.args:
                self.expr(a, s)
            return
        raise PyxSemanticError(f"expressão desconhecida: {n}")
