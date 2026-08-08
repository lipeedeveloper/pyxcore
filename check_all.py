from __future__ import annotations

import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COMMANDS = [
    ["pyx", "doctor"],
    ["pyx", "run", "examples/structs.pyx"],
    ["pyx", "run", "examples/errors.pyx"],
    ["pyx", "run", "examples/database/sql.pyx"],
    ["pyx", "run", "examples/full_app/main.pyx"],
    ["pyx", "test"],
]

def main() -> int:
    failed = 0
    for cmd in COMMANDS:
        print("$", " ".join(cmd))
        result = subprocess.run(cmd, cwd=ROOT)
        if result.returncode != 0:
            failed += 1
            print("FAIL:", " ".join(cmd))
        print()
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
