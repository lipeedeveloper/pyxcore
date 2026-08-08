from __future__ import annotations

import json
import os
import shutil
import http.server
import socketserver
from pathlib import Path

CONFIG = Path("pyxcore.toml")
LOCK = Path("pyxcore.lock.json")
PACKAGES = Path(".pyx/packages")
GLOBAL_CACHE = Path.home() / ".pyxcore" / "packages"
DEFAULT_REGISTRY = Path(os.environ.get("PYX_REGISTRY", str(Path.home() / ".pyxcore" / "registry")))

def _project_meta(root=Path(".")):
    cfg = root / "pyxcore.toml"
    name, version, entry = root.resolve().name, "0.1.0", "main.pyx"
    if cfg.exists():
        section = None
        for raw in cfg.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("[") and line.endswith("]"):
                section = line.strip("[]")
                continue
            if section == "project" and "=" in line:
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k == "name": name = v
                if k == "version": version = v
                if k == "entry": entry = v
    return {"name": name, "version": version, "entry": entry}

def init_project(name="app"):
    root = Path(name)
    root.mkdir(parents=True, exist_ok=True)
    (root / "src").mkdir(exist_ok=True)
    (root / "tests").mkdir(exist_ok=True)
    (root / "main.pyx").write_text('fn main() {\n    println("Hello from PyxCore")\n}\n', encoding="utf-8")
    (root / "pyxcore.toml").write_text(f'[project]\nname = "{name}"\nversion = "0.1.0"\nentry = "main.pyx"\n\n[dependencies]\n', encoding="utf-8")
    return str(root)

def _read_config():
    if not CONFIG.exists():
        CONFIG.write_text('[project]\nname = "app"\nversion = "0.1.0"\nentry = "main.pyx"\n\n[dependencies]\n', encoding="utf-8")
    return CONFIG.read_text(encoding="utf-8")

def _write_config(text):
    CONFIG.write_text(text.rstrip() + "\n", encoding="utf-8")

def add_dependency(package, version="latest"):
    text = _read_config()
    if "[dependencies]" not in text:
        text += "\n[dependencies]\n"
    lines = [line for line in text.splitlines() if not line.strip().startswith(package + " =")]
    lines.append(f'{package} = "{version}"')
    _write_config("\n".join(lines))
    return {"package": package, "version": version}

def remove_dependency(package):
    text = _read_config()
    lines = [line for line in text.splitlines() if not line.strip().startswith(package + " =")]
    _write_config("\n".join(lines))
    if LOCK.exists():
        lock = json.loads(LOCK.read_text(encoding="utf-8"))
        lock.get("dependencies", {}).pop(package, None)
        LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False), encoding="utf-8")
    target = PACKAGES / package
    if target.exists():
        shutil.rmtree(target)
    return {"removed": package}

def _dependencies():
    text = _read_config()
    in_deps = False
    deps = {}
    for raw in text.splitlines():
        line = raw.strip()
        if line == "[dependencies]":
            in_deps = True
            continue
        if line.startswith("[") and line.endswith("]"):
            in_deps = False
        if in_deps and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            deps[k.strip()] = v.strip().strip('"').strip("'")
    return deps

def registry_init(path=None):
    root = Path(path or DEFAULT_REGISTRY)
    (root / "packages").mkdir(parents=True, exist_ok=True)
    index = root / "index.json"
    if not index.exists():
        index.write_text(json.dumps({"packages": {}}, indent=2), encoding="utf-8")
    return {"registry": str(root), "index": str(index)}

def _registry_index(root):
    root = Path(root)
    registry_init(root)
    return root / "index.json"

def publish(dry_run=True, registry=None):
    root = Path(registry or DEFAULT_REGISTRY)
    meta = _project_meta(Path("."))
    if dry_run:
        return {"status": "dry-run", "package": meta, "registry": str(root)}

    registry_init(root)
    pkg_dir = root / "packages" / meta["name"] / meta["version"]
    if pkg_dir.exists():
        shutil.rmtree(pkg_dir)
    ignore = shutil.ignore_patterns(".git", "__pycache__", ".venv", "venv", ".pyx/packages")
    shutil.copytree(Path("."), pkg_dir, ignore=ignore)

    index_path = _registry_index(root)
    index = json.loads(index_path.read_text(encoding="utf-8"))
    index.setdefault("packages", {}).setdefault(meta["name"], {})[meta["version"]] = {
        "path": str(pkg_dir),
        "entry": meta["entry"],
    }
    index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"status": "published", "package": meta, "registry": str(root), "path": str(pkg_dir)}

def _copy_placeholder(name, version, target):
    target.mkdir(parents=True, exist_ok=True)
    (target / "package.json").write_text(json.dumps({"name": name, "version": version, "placeholder": True}, indent=2), encoding="utf-8")
    (target / "index.pyx").write_text(f'fn {name}_info() {{\n    return "{name}@{version}"\n}}\n', encoding="utf-8")

def install_dependencies(registry=None):
    deps = _dependencies()
    PACKAGES.mkdir(parents=True, exist_ok=True)
    GLOBAL_CACHE.mkdir(parents=True, exist_ok=True)
    root = Path(registry or DEFAULT_REGISTRY)
    index = {"packages": {}}
    if (root / "index.json").exists():
        index = json.loads((root / "index.json").read_text(encoding="utf-8"))

    lock = {"lockfileVersion": 3, "registry": str(root), "dependencies": {}}

    for name, version in deps.items():
        versions = index.get("packages", {}).get(name, {})
        chosen = version if version != "latest" else (sorted(versions.keys())[-1] if versions else version)
        local_dir = PACKAGES / name
        if local_dir.exists():
            shutil.rmtree(local_dir)

        if chosen in versions:
            shutil.copytree(Path(versions[chosen]["path"]), local_dir)
            source = "registry"
        else:
            print(f"aviso: dependência '{name}' não encontrada no registry — instalando placeholder (não é código real)")
            _copy_placeholder(name, version, local_dir)
            source = "placeholder"

        lock["dependencies"][name] = {"version": chosen, "path": str(local_dir), "source": source}

    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False), encoding="utf-8")
    return lock

def list_dependencies():
    return _dependencies()

def registry_serve(path=None, host="127.0.0.1", port=8765):
    root = Path(path or DEFAULT_REGISTRY)
    registry_init(root)
    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(root), **kwargs)
    with socketserver.TCPServer((host, int(port)), Handler) as httpd:
        print(f"PyxCore registry serving {root} at http://{host}:{port}")
        httpd.serve_forever()
