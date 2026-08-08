from __future__ import annotations

from pathlib import Path

from pyxcore.compiler.ast import *
from pyxcore.compiler.errors import PyxSemanticError
from pyxcore.compiler.pipeline import parse_and_analyze

try:
    from llvmlite import ir, binding
except Exception:  # pragma: no cover
    ir = None
    binding = None

def _require_llvm():
    if ir is None or binding is None:
        raise RuntimeError("llvmlite não está instalado. Instale com: pip install llvmlite")

def _is_int_type(t):
    return t in (None, "int", "number")

class LLVMCompiler:
    """
    Backend LLVM real para subset numérico da PyxCore.

    Suporta funções com parâmetros int, retorno int, let int, return,
    chamadas de função e operadores + - * / % comparações simples.
    """

    def __init__(self, module_name="pyxcore_module"):
        _require_llvm()
        self.module = ir.Module(name=module_name)
        self.i64 = ir.IntType(64)
        self.i1 = ir.IntType(1)
        self.functions = {}

    def compile_program(self, program):
        # declare function prototypes first
        for node in program.body:
            if isinstance(node, FunctionDecl):
                if not _is_int_type(node.return_type):
                    raise PyxSemanticError(
                        f"LLVM backend suporta apenas retorno int/number em '{node.name}', veio '{node.return_type}'"
                    )
                for pt in (node.param_types or []):
                    if not _is_int_type(pt):
                        raise PyxSemanticError(
                            f"LLVM backend suporta apenas parâmetros int/number em '{node.name}', veio '{pt}'"
                        )
                ret = self.i64
                args = [self.i64 for _ in node.params]
                fnty = ir.FunctionType(ret, args)
                fn = ir.Function(self.module, fnty, name=node.name)
                for arg, name in zip(fn.args, node.params):
                    arg.name = name
                self.functions[node.name] = (fn, node)

        for node in program.body:
            if isinstance(node, FunctionDecl):
                self.compile_function(node)

        return str(self.module)

    def compile_function(self, fn_decl):
        fn, _decl = self.functions[fn_decl.name]
        if fn.blocks:
            return
        block = fn.append_basic_block("entry")
        builder = ir.IRBuilder(block)
        vars = {arg.name: arg for arg in fn.args}

        returned = False
        for stmt in fn_decl.body:
            if isinstance(stmt, LetStmt):
                value = self.expr(stmt.value, builder, vars)
                vars[stmt.name] = value
                continue
            if isinstance(stmt, ReturnStmt):
                builder.ret(self.expr(stmt.value, builder, vars))
                returned = True
                break
            if isinstance(stmt, ExprStmt):
                self.expr(stmt.expr, builder, vars)
                continue
            raise PyxSemanticError(f"LLVM backend suporta apenas let/return/expr no momento, veio {type(stmt).__name__}")

        if not returned:
            builder.ret(ir.Constant(self.i64, 0))

    def expr(self, expr, builder, vars):
        if isinstance(expr, LiteralExpr):
            if isinstance(expr.value, bool):
                return ir.Constant(self.i64, 1 if expr.value else 0)
            if isinstance(expr.value, int):
                return ir.Constant(self.i64, expr.value)
            raise PyxSemanticError("LLVM backend suporta apenas literais int/bool")

        if isinstance(expr, IdentifierExpr):
            if expr.name not in vars:
                raise PyxSemanticError(f"LLVM: variável não definida: {expr.name}")
            return vars[expr.name]

        if isinstance(expr, BinaryExpr):
            a = self.expr(expr.left, builder, vars)
            b = self.expr(expr.right, builder, vars)
            if expr.op == "+": return builder.add(a, b)
            if expr.op == "-": return builder.sub(a, b)
            if expr.op == "*": return builder.mul(a, b)
            if expr.op == "/": return builder.sdiv(a, b)
            if expr.op == "%": return builder.srem(a, b)
            if expr.op in ("==", "!=", ">", ">=", "<", "<="):
                pred = {"==":"==", "!=":"!=", ">":">", ">=":">=", "<":"<", "<=":"<="}[expr.op]
                cmp = builder.icmp_signed(pred, a, b)
                return builder.zext(cmp, self.i64)
            raise PyxSemanticError(f"LLVM: operador não suportado: {expr.op}")

        if isinstance(expr, CallExpr):
            if expr.name not in self.functions:
                raise PyxSemanticError(f"LLVM: função não definida: {expr.name}")
            fn, _ = self.functions[expr.name]
            args = [self.expr(a, builder, vars) for a in expr.args]
            return builder.call(fn, args)

        if isinstance(expr, UnaryExpr):
            value = self.expr(expr.value, builder, vars)
            if expr.op == "-":
                return builder.neg(value)
            if expr.op == "!":
                cmp = builder.icmp_unsigned("==", value, ir.Constant(self.i64, 0))
                return builder.zext(cmp, self.i64)

        raise PyxSemanticError(f"LLVM backend não suporta expressão: {type(expr).__name__}")

def compile_source_to_llvm(source: str, filename="<memory>"):
    program = parse_and_analyze(source, filename)
    return LLVMCompiler(Path(filename).stem).compile_program(program)

def jit_run_main(source: str, filename="<memory>"):
    _require_llvm()
    llvm_ir = compile_source_to_llvm(source, filename)
    try:
        binding.initialize_native_target()
    except Exception:
        pass
    try:
        binding.initialize_native_asmprinter()
    except Exception:
        pass

    target = binding.Target.from_default_triple()
    target_machine = target.create_target_machine()
    backing_mod = binding.parse_assembly("")
    engine = binding.create_mcjit_compiler(backing_mod, target_machine)

    mod = binding.parse_assembly(llvm_ir)
    mod.verify()
    engine.add_module(mod)
    engine.finalize_object()
    engine.run_static_constructors()

    addr = engine.get_function_address("main")
    if not addr:
        raise RuntimeError("função main não encontrada no módulo LLVM")

    import ctypes
    cfunc = ctypes.CFUNCTYPE(ctypes.c_longlong)(addr)
    return cfunc()

def emit_object(source: str, filename="<memory>", output="a.o"):
    _require_llvm()
    llvm_ir = compile_source_to_llvm(source, filename)
    try:
        binding.initialize_native_target()
    except Exception:
        pass
    try:
        binding.initialize_native_asmprinter()
    except Exception:
        pass
    target = binding.Target.from_default_triple()
    tm = target.create_target_machine()
    mod = binding.parse_assembly(llvm_ir)
    mod.verify()
    obj = tm.emit_object(mod)
    Path(output).write_bytes(obj)
    return output
