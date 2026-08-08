from pathlib import Path
from pyxcore.compiler.pipeline import run_source

def run_tests(path="tests"):
    root = Path(path)
    if not root.exists():
        print(f"pasta de testes não encontrada: {root}")
        return 1

    files = sorted(root.rglob("*.pyx"))
    failed = 0

    for file in files:
        source = file.read_text(encoding="utf-8")
        expect_error = source.lstrip().startswith("// expect-error")
        try:
            run_source(source, str(file))
            if expect_error:
                failed += 1
                print(f"FAIL {file}: esperava erro, mas passou")
            else:
                print(f"OK {file}")
        except Exception as exc:
            if expect_error:
                print(f"OK {file} erro esperado: {exc}")
            else:
                failed += 1
                print(f"FAIL {file}: {exc}")

    print(f"{len(files) - failed}/{len(files)} testes passaram")
    return 1 if failed else 0
