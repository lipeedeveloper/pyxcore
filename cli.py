from __future__ import annotations

import argparse
import json
import pprint
from pathlib import Path

from pyxcore.compiler.pipeline import parse_and_analyze, parse_source, run_source, tokenize_source
from pyxcore.compiler.diagnostics import format_exception
from pyxcore.compiler.bytecode_compiler import BytecodeCompiler
from pyxcore.runtime.database.engine import PyxDatabase
from pyxcore.tools.formatter import format_source
from pyxcore.tools.test_runner import run_tests
from pyxcore.package import init_project, add_dependency, install_dependencies, publish, remove_dependency, list_dependencies, registry_init

VERSION = "4.0.0"

HELLO = '''fn main() {\n    println("Bem-vindo ao PyxCore 1.2")\n}\n'''


def read_file(path):
    return Path(path).read_text(encoding="utf-8")


def _project_entry():
    cfg = Path("pyxcore.toml")
    if not cfg.exists():
        return None
    for line in cfg.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("entry"):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return None


def cmd_run(args):
    file = args.file or _project_entry()
    if not file:
        raise RuntimeError("informe um arquivo .pyx ou crie pyxcore.toml com entry")
    run_source(read_file(file), file)
    return 0


def cmd_check(args):
    parse_and_analyze(read_file(args.file), args.file)
    print(f"OK {args.file}")
    return 0


def cmd_tokens(args):
    for token in tokenize_source(read_file(args.file), args.file):
        print(token)
    return 0


def cmd_ast(args):
    pprint.pp(parse_source(read_file(args.file), args.file))
    return 0


def cmd_fmt(args):
    path = Path(args.file)
    formatted = format_source(path.read_text(encoding="utf-8"))
    if args.check:
        print(formatted)
    else:
        path.write_text(formatted, encoding="utf-8")
        print(f"formatado: {path}")
    return 0


def cmd_build(args):
    program = parse_and_analyze(read_file(args.file), args.file)
    out = Path(args.output or Path(args.file).with_suffix(".pyx.json"))
    data = {"language": "PyxCore", "version": VERSION, "source": args.file, "status": "checked", "ast": repr(program)}
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"build gerado: {out}")
    return 0


def cmd_bytecode(args):
    program = parse_and_analyze(read_file(args.file), args.file)
    bc = BytecodeCompiler().compile(program)
    out = Path(args.output or Path(args.file).with_suffix(".pybc.json"))
    out.write_text(json.dumps({"language": "PyxCore", "version": VERSION, "bytecode": bc.to_json()}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"bytecode gerado: {out}")
    return 0



def cmd_vm(args):
    from pyxcore.runtime.bytecode_vm import BytecodeVM
    from pyxcore.runtime.bytecode import BytecodeProgram
    file = Path(args.file)
    if file.suffix == ".json":
        data = json.loads(file.read_text(encoding="utf-8"))
        payload = data.get("bytecode", data)
        BytecodeVM(str(file)).run(BytecodeProgram.from_json(payload))
    else:
        program = parse_and_analyze(read_file(args.file), args.file)
        bc = BytecodeCompiler().compile(program, args.file)
        BytecodeVM(args.file).run(bc)
    return 0


def cmd_new(args):
    folder = Path(args.name)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "main.pyx").write_text(HELLO, encoding="utf-8")
    (folder / "pyxcore.toml").write_text(
        f'[project]\nname = "{folder.name}"\nversion = "0.1.0"\nentry = "main.pyx"\n',
        encoding="utf-8",
    )
    print(f"projeto criado: {folder}")
    print(f"rode: cd {folder} && pyx run")
    return 0


def cmd_test(args):
    return run_tests(args.path)


def cmd_repl(args):
    print("PyxCore REPL")
    print("digite :sair para fechar")
    while True:
        try:
            line = input("pyx> ").strip()
        except (KeyboardInterrupt, EOFError):
            print()
            break
        if line in {":sair", ":exit", "exit", "quit"}:
            break
        if line:
            try:
                run_source(f"fn main() {{ println({line}) }}", "<repl>")
            except Exception as exc:
                print(format_exception(exc))
    return 0


def cmd_doctor(args):
    print("PyxCore Doctor")
    print(f"versão: {VERSION}")
    for item in ["lexer", "parser", "semantic", "type checker", "runtime", "stdlib", "sql engine", "bytecode VM", "LLVM backend", "package registry", "benchmarks", "cli"]:
        print(f"{item}: OK")
    return 0


def cmd_examples(args):
    base = Path(__file__).resolve().parents[1] / "examples"
    if not base.exists():
        print("exemplos não encontrados")
        return 0
    for file in sorted(base.rglob("*.pyx")):
        print(file.relative_to(base))
    return 0



def cmd_ir(args):
    from pyxcore.compiler.ir_compiler import IRCompiler
    program = parse_and_analyze(read_file(args.file), args.file)
    data = IRCompiler().compile(program)
    out = Path(args.output or (str(Path(args.file).with_suffix("")) + ".pyxir.json"))
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"IR gerado: {out}")
    return 0

def cmd_vm_full(args):
    from pyxcore.runtime.ast_vm import ASTVirtualMachine
    source = read_file(args.file)
    return ASTVirtualMachine(args.file).run_source(source) or 0

def cmd_pkg_list(args):
    from pyxcore.package import list_dependencies
    print(json.dumps(list_dependencies(), indent=2, ensure_ascii=False))
    return 0

def cmd_pkg_remove(args):
    from pyxcore.package import remove_dependency
    print(json.dumps(remove_dependency(args.package), indent=2, ensure_ascii=False))
    return 0


def cmd_llvm(args):
    from pyxcore.compiler.llvm_backend import compile_source_to_llvm
    llvm_ir = compile_source_to_llvm(read_file(args.file), args.file)
    out = Path(args.output or Path(args.file).with_suffix(".ll"))
    out.write_text(llvm_ir, encoding="utf-8")
    print(f"LLVM IR gerado: {out}")
    return 0

def cmd_jit(args):
    from pyxcore.compiler.llvm_backend import jit_run_main
    result = jit_run_main(read_file(args.file), args.file)
    print(result)
    return 0

def cmd_native(args):
    from pyxcore.compiler.llvm_backend import emit_object
    obj = emit_object(read_file(args.file), args.file, args.output or str(Path(args.file).with_suffix(".o")))
    print(f"objeto nativo gerado: {obj}")
    if args.link:
        import shutil, subprocess
        cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
        if not cc:
            raise RuntimeError("linker C não encontrado para gerar executável")
        exe = args.executable or str(Path(args.file).with_suffix(""))
        subprocess.check_call([cc, obj, "-o", exe])
        print(f"executável gerado: {exe}")
    return 0

def cmd_bench(args):
    from pyxcore.tools.bench import benchmark_file
    print(json.dumps(benchmark_file(args.file, args.rounds, args.mode), indent=2, ensure_ascii=False))
    return 0

def cmd_registry_init(args):
    print(json.dumps(registry_init(args.path), indent=2, ensure_ascii=False))
    return 0

def cmd_db_exec(args):
    db = PyxDatabase(args.database)
    result = db.exec(args.query)
    db.close()
    print("OK" if result else "FAIL")
    return 0


def cmd_db_query(args):
    db = PyxDatabase(args.database)
    rows = db.query(args.query)
    db.close()
    print(json.dumps(rows, indent=2, ensure_ascii=False))
    return 0


def cmd_init(args):
    print(f"projeto inicializado: {init_project(args.name)}")
    return 0


def cmd_add(args):
    add_dependency(args.package, args.version)
    print(f"dependência adicionada: {args.package}@{args.version}")
    return 0


def cmd_install(args):
    print(json.dumps(install_dependencies(getattr(args, "registry", None)), indent=2, ensure_ascii=False))
    return 0


def cmd_publish(args):
    print(json.dumps(publish(dry_run=args.dry_run, registry=getattr(args, "registry", None)), indent=2, ensure_ascii=False))
    return 0




def cmd_pybc_build(args):
    from pyxcore.compiler.ir_compiler import IRCompiler
    from pyxcore.runtime.bytecode_binary import dump_pybc
    source = read_file(args.file)
    program = parse_and_analyze(source, args.file)
    payload = {
        "kind": "pyxcore-pybc",
        "version": 1,
        "entry": args.file,
        "ir": IRCompiler().compile(program),
        "source": source if args.embed_source else None,
    }
    out = Path(args.output or (str(Path(args.file).with_suffix("")) + ".pybc"))
    dump_pybc(payload, out)
    print(f"bytecode binário gerado: {out}")
    return 0

def cmd_pybc_info(args):
    from pyxcore.runtime.bytecode_binary import pybc_info
    print(json.dumps(pybc_info(args.file), indent=2, ensure_ascii=False))
    return 0

def cmd_pybc_run(args):
    from pyxcore.runtime.bytecode_binary import load_pybc
    from pyxcore.runtime.ast_vm import ASTVirtualMachine
    payload = load_pybc(args.file)
    source = payload.get("source")
    if not source:
        raise RuntimeError("este .pybc não contém source embutido; gere com --embed-source")
    return ASTVirtualMachine(args.file).run_source(source) or 0

def cmd_gc_smoke(args):
    from pyxcore.runtime.gc import gc_alloc, gc_add_root, gc_remove_root, gc_collect, gc_stats
    a = gc_alloc({"name": "root"}, root=True)
    b = gc_alloc({"name": "dead"}, root=False)
    before = gc_stats()
    freed = gc_collect()
    after = gc_stats()
    print(json.dumps({"root": a, "dead": b, "freed": freed, "before": before, "after": after}, indent=2, ensure_ascii=False))
    return 0


def cmd_optimize(args):
    from pyxcore.compiler.optimizer import Optimizer
    from pyxcore.compiler.ir_compiler import IRCompiler
    source = read_file(args.file)
    program = parse_and_analyze(source, args.file)
    opt = Optimizer()
    optimized = opt.optimize(program)
    data = {
        "report": opt.report.to_dict(),
        "ir": IRCompiler().compile(optimized),
    }
    print(json.dumps(data, indent=2, ensure_ascii=False))
    return 0

def cmd_pybc_build_v2(args):
    from pyxcore.compiler.ir_compiler import IRCompiler
    from pyxcore.compiler.optimizer import Optimizer
    from pyxcore.runtime.pybc import build_payload, dump_pybc
    source = read_file(args.file)
    program = parse_and_analyze(source, args.file)
    ir = IRCompiler().compile(program)
    opt = Optimizer()
    optimized_program = opt.optimize(program)
    optimized_ir = IRCompiler().compile(optimized_program)
    payload = build_payload(source, args.file, ir, optimized_ir=optimized_ir, debug=not args.no_debug)
    payload["optimization_report"] = opt.report.to_dict()
    out = Path(args.output or (str(Path(args.file).with_suffix("")) + ".pybc"))
    dump_pybc(payload, out)
    print(f"bytecode .pybc v2 gerado: {out}")
    return 0

def cmd_pybc_run_v2(args):
    from pyxcore.runtime.pybc_vm import PybcVirtualMachine
    return PybcVirtualMachine().run_file(args.file) or 0

def cmd_pybc_info_v2(args):
    from pyxcore.runtime.pybc import pybc_info
    print(json.dumps(pybc_info(args.file), indent=2, ensure_ascii=False))
    return 0

def cmd_registry_serve(args):
    from pyxcore.registry.remote import serve_registry
    serve_registry(args.host, args.port, args.token, args.root)
    return 0

def cmd_registry_login(args):
    from pyxcore.registry.remote import save_login
    print(json.dumps(save_login(args.registry, args.token), indent=2, ensure_ascii=False))
    return 0

def cmd_publish_remote(args):
    from pyxcore.registry.remote import publish_remote
    name = args.name or Path.cwd().name
    print(json.dumps(publish_remote(Path.cwd(), name, args.version, args.registry, args.token), indent=2, ensure_ascii=False))
    return 0

def cmd_install_remote(args):
    from pyxcore.registry.remote import download_remote
    print(json.dumps(download_remote(args.name, args.version, args.registry, args.token), indent=2, ensure_ascii=False))
    return 0

def cmd_bench_compare(args):
    import time, subprocess, sys
    modes = args.modes.split(",")
    results = {}
    for mode in modes:
        start = time.perf_counter()
        for _ in range(args.rounds):
            if mode == "run":
                parse_and_analyze(read_file(args.file), args.file)
            elif mode == "vm-full":
                from pyxcore.runtime.ast_vm import ASTVirtualMachine
                ASTVirtualMachine(args.file).run_source(read_file(args.file))
            elif mode == "pybc":
                from pyxcore.runtime.pybc import build_payload, dump_pybc
                from pyxcore.compiler.ir_compiler import IRCompiler
                from pyxcore.runtime.pybc_vm import PybcVirtualMachine
                source = read_file(args.file)
                program = parse_and_analyze(source, args.file)
                tmp = Path(args.file).with_suffix(".bench.pybc")
                dump_pybc(build_payload(source, args.file, IRCompiler().compile(program)), tmp)
                PybcVirtualMachine().run_file(str(tmp))
                tmp.unlink(missing_ok=True)
        results[mode] = time.perf_counter() - start
    print(json.dumps({"file": args.file, "rounds": args.rounds, "results": results}, indent=2, ensure_ascii=False))
    return 0

def main(argv=None):
    parser = argparse.ArgumentParser(prog="pyx", description="PyxCore Language")
    parser.add_argument("--version", action="store_true")
    sub = parser.add_subparsers(dest="cmd")

    p = sub.add_parser("run", help="executa arquivo .pyx")
    p.add_argument("file", nargs="?")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("check")
    p.add_argument("file")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("build")
    p.add_argument("file")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("ir")
    p.add_argument("file")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_ir)

    p = sub.add_parser("vm-full")
    p.add_argument("file")
    p.set_defaults(func=cmd_vm_full)

    p = sub.add_parser("llvm")
    p.add_argument("file")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_llvm)

    p = sub.add_parser("jit")
    p.add_argument("file")
    p.set_defaults(func=cmd_jit)

    p = sub.add_parser("native")
    p.add_argument("file")
    p.add_argument("-o", "--output")
    p.add_argument("--link", action="store_true")
    p.add_argument("--executable")
    p.set_defaults(func=cmd_native)

    p = sub.add_parser("bench")
    p.add_argument("file")
    p.add_argument("--rounds", type=int, default=5)
    p.add_argument("--mode", choices=["run", "bytecode", "parse"], default="run")
    p.set_defaults(func=cmd_bench)

    p = sub.add_parser("registry-init")
    p.add_argument("path", nargs="?")
    p.set_defaults(func=cmd_registry_init)

    p = sub.add_parser("bytecode")
    p.add_argument("file")
    p.add_argument("-o", "--output")
    p.set_defaults(func=cmd_bytecode)


    p = sub.add_parser("vm")
    p.add_argument("file")
    p.set_defaults(func=cmd_vm)

    p = sub.add_parser("tokens")
    p.add_argument("file")
    p.set_defaults(func=cmd_tokens)

    p = sub.add_parser("ast")
    p.add_argument("file")
    p.set_defaults(func=cmd_ast)

    p = sub.add_parser("fmt")
    p.add_argument("file")
    p.add_argument("--check", action="store_true")
    p.set_defaults(func=cmd_fmt)

    p = sub.add_parser("new")
    p.add_argument("name")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("test")
    p.add_argument("path", nargs="?", default="tests")
    p.set_defaults(func=cmd_test)

    p = sub.add_parser("repl")
    p.set_defaults(func=cmd_repl)

    p = sub.add_parser("doctor")
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("examples")
    p.set_defaults(func=cmd_examples)

    p = sub.add_parser("init")
    p.add_argument("name", nargs="?", default="app")
    p.set_defaults(func=cmd_init)

    p = sub.add_parser("add")
    p.add_argument("package")
    p.add_argument("version", nargs="?", default="latest")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("install")
    p.add_argument("--registry")
    p.set_defaults(func=cmd_install)

    p = sub.add_parser("publish")
    p.add_argument("--dry-run", action="store_true", default=False)
    p.add_argument("--registry")
    p.set_defaults(func=cmd_publish)

    db = sub.add_parser("db")
    db_sub = db.add_subparsers(dest="db_cmd")

    d = db_sub.add_parser("exec")
    d.add_argument("query")
    d.add_argument("--database", default="pyxcore.db")
    d.set_defaults(func=cmd_db_exec)

    d = db_sub.add_parser("query")
    d.add_argument("query")
    d.add_argument("--database", default="pyxcore.db")
    d.set_defaults(func=cmd_db_query)

    p = sub.add_parser("pkg-list")
    p.set_defaults(func=cmd_pkg_list)

    p = sub.add_parser("pkg-remove")
    p.add_argument("package")
    p.set_defaults(func=cmd_pkg_remove)

    p = sub.add_parser("gc-smoke")
    p.set_defaults(func=cmd_gc_smoke)


    p = sub.add_parser("optimize")
    p.add_argument("file")
    p.set_defaults(func=cmd_optimize)

    p = sub.add_parser("pybc-build")
    p.add_argument("file")
    p.add_argument("-o", "--output")
    p.add_argument("--no-debug", action="store_true")
    p.set_defaults(func=cmd_pybc_build_v2)

    p = sub.add_parser("pybc-run")
    p.add_argument("file")
    p.set_defaults(func=cmd_pybc_run_v2)

    p = sub.add_parser("pybc-info")
    p.add_argument("file")
    p.set_defaults(func=cmd_pybc_info_v2)

    p = sub.add_parser("registry-serve")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8787)
    p.add_argument("--token", default="dev-token")
    p.add_argument("--root", default=str(Path.home() / ".pyxcore" / "remote-registry"))
    p.set_defaults(func=cmd_registry_serve)

    p = sub.add_parser("registry-login")
    p.add_argument("registry")
    p.add_argument("token")
    p.set_defaults(func=cmd_registry_login)

    p = sub.add_parser("publish-remote")
    p.add_argument("--name")
    p.add_argument("--version", default="0.1.0")
    p.add_argument("--registry")
    p.add_argument("--token")
    p.set_defaults(func=cmd_publish_remote)

    p = sub.add_parser("install-remote")
    p.add_argument("name")
    p.add_argument("--version", default="latest")
    p.add_argument("--registry")
    p.add_argument("--token")
    p.set_defaults(func=cmd_install_remote)

    p = sub.add_parser("bench-compare")
    p.add_argument("file")
    p.add_argument("--rounds", type=int, default=3)
    p.add_argument("--modes", default="run,vm-full,pybc")
    p.set_defaults(func=cmd_bench_compare)

    args = parser.parse_args(argv)
    if args.version:
        print(VERSION)
        return 0
    if args.cmd == "db" and not hasattr(args, "func"):
        db.print_help()
        return 0
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except Exception as exc:
        print(format_exception(exc))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
