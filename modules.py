from __future__ import annotations

from pathlib import Path

class ModuleResolutionError(Exception):
    pass

class ModuleResolver:
    def __init__(self, base_dir: str | Path):
        self.base_dir = Path(base_dir).resolve()

    def project_root(self) -> Path:
        cur = self.base_dir
        while True:
            if (cur / "pyxcore.toml").exists():
                return cur
            if cur.parent == cur:
                return self.base_dir
            cur = cur.parent

    def resolve(self, import_path: str) -> Path:
        raw = import_path.strip()

        candidates = []
        if raw.endswith(".pyx") or "/" in raw or "\\" in raw:
            candidates.append((self.base_dir / raw).resolve())
            candidates.append((self.project_root() / raw).resolve())

        module = raw.replace(".", "/") + ".pyx"
        for base in [
            self.base_dir,
            self.project_root(),
            self.project_root() / "src",
            self.project_root() / "lib",
            self.project_root() / ".pyx" / "packages",
        ]:
            candidates.append((base / module).resolve())
            candidates.append((base / raw / "index.pyx").resolve())

        seen = set()
        for candidate in candidates:
            if candidate in seen:
                continue
            seen.add(candidate)
            if candidate.exists():
                return candidate

        raise ModuleResolutionError(f"módulo não encontrado: {import_path}")
