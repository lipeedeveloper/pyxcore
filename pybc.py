from __future__ import annotations

import json
import struct
import time
import zlib
import hashlib
from pathlib import Path

MAGIC = b"PYXBC2\0"
VERSION = 2

class PybcError(Exception):
    pass

def source_hash(source: str) -> str:
    return hashlib.sha256(source.encode("utf-8")).hexdigest()

def build_payload(source: str, filename: str, ir: dict, optimized_ir: dict | None = None, debug: bool = True) -> dict:
    lines = source.splitlines()
    return {
        "kind": "pyxcore-pybc",
        "version": VERSION,
        "created_at": int(time.time()),
        "entry": filename,
        "source_hash": source_hash(source),
        "debug": {
            "enabled": debug,
            "filename": filename,
            "line_count": len(lines),
            "lines": lines if debug else [],
        },
        "ir": ir,
        "optimized_ir": optimized_ir or ir,
        "stack_trace": [],
        "source": source,
    }

def dump_pybc(payload: dict, path: str | Path) -> Path:
    path = Path(path)
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    compressed = zlib.compress(raw, level=9)
    header = MAGIC + struct.pack(">II", VERSION, len(compressed))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(header + compressed)
    write_cache(path, payload)
    return path

def load_pybc(path: str | Path) -> dict:
    path = Path(path)
    raw = path.read_bytes()

    # Backward compatibility for v1 container.
    if raw.startswith(b"PYXBC\0"):
        magic = b"PYXBC\0"
        version, size = struct.unpack(">II", raw[len(magic):len(magic)+8])
        payload = raw[len(magic)+8:]
        if len(payload) != size:
            raise PybcError("arquivo .pybc v1 corrompido")
        return json.loads(zlib.decompress(payload).decode("utf-8"))

    if not raw.startswith(MAGIC):
        raise PybcError("arquivo .pybc inválido")
    version, size = struct.unpack(">II", raw[len(MAGIC):len(MAGIC)+8])
    if version != VERSION:
        raise PybcError(f"versão .pybc não suportada: {version}")
    payload = raw[len(MAGIC)+8:]
    if len(payload) != size:
        raise PybcError("arquivo .pybc corrompido")
    return json.loads(zlib.decompress(payload).decode("utf-8"))

def pybc_info(path: str | Path) -> dict:
    path = Path(path)
    raw = path.read_bytes()
    payload = load_pybc(path)
    return {
        "version": payload.get("version"),
        "entry": payload.get("entry"),
        "source_hash": payload.get("source_hash"),
        "debug": payload.get("debug", {}).get("enabled", False),
        "bytes": len(raw),
        "cache": str(cache_path(path)),
    }

def cache_path(path: str | Path) -> Path:
    path = Path(path)
    return path.with_suffix(path.suffix + ".cache.json")

def write_cache(path: str | Path, payload: dict) -> None:
    cache = {
        "entry": payload.get("entry"),
        "source_hash": payload.get("source_hash"),
        "created_at": payload.get("created_at"),
        "version": payload.get("version"),
    }
    cache_path(path).write_text(json.dumps(cache, indent=2, ensure_ascii=False), encoding="utf-8")

def stack_trace_from_exception(payload: dict, exc: Exception) -> str:
    debug = payload.get("debug", {})
    filename = debug.get("filename") or payload.get("entry") or "<pybc>"
    return f"PyxCore stack trace:\n  at {filename}\ncaused by: {exc}"
