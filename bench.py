from __future__ import annotations

import statistics
import time
from pathlib import Path

from pyxcore.compiler.pipeline import parse_and_analyze, run_source
from pyxcore.compiler.bytecode_compiler import BytecodeCompiler
from pyxcore.runtime.bytecode_vm import BytecodeVM

def benchmark_file(path, rounds=5, mode="run"):
    path = Path(path)
    source = path.read_text(encoding="utf-8")
    times = []

    for _ in range(int(rounds)):
        start = time.perf_counter()
        if mode == "run":
            run_source(source, str(path))
        elif mode == "bytecode":
            program = parse_and_analyze(source, str(path))
            bc = BytecodeCompiler().compile(program, str(path))
            BytecodeVM(str(path)).run(bc)
        elif mode == "parse":
            parse_and_analyze(source, str(path))
        else:
            raise ValueError(f"modo inválido: {mode}")
        times.append(time.perf_counter() - start)

    return {
        "file": str(path),
        "mode": mode,
        "rounds": int(rounds),
        "min": min(times),
        "max": max(times),
        "mean": statistics.mean(times),
        "median": statistics.median(times),
    }
