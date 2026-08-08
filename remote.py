from __future__ import annotations

import hashlib
import http.server
import json
import os
import shutil
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

REGISTRY_HOME = Path.home() / ".pyxcore" / "remote-registry"
CONFIG_HOME = Path.home() / ".pyxcore"
TOKEN_FILE = CONFIG_HOME / "token.json"

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 256), b""):
            h.update(chunk)
    return h.hexdigest()

def save_login(registry_url: str, token: str):
    CONFIG_HOME.mkdir(parents=True, exist_ok=True)
    TOKEN_FILE.write_text(json.dumps({"registry": registry_url.rstrip("/"), "token": token}, indent=2), encoding="utf-8")
    return {"registry": registry_url.rstrip("/"), "token_saved": True}

def load_login():
    if not TOKEN_FILE.exists():
        return {}
    return json.loads(TOKEN_FILE.read_text(encoding="utf-8"))

def make_tarball(project_dir: str | Path, name: str, version: str) -> Path:
    project_dir = Path(project_dir)
    out = Path(tempfile.gettempdir()) / f"{name}-{version}.tar.gz"
    if out.exists():
        out.unlink()
    with tarfile.open(out, "w:gz") as tar:
        for path in project_dir.rglob("*"):
            if path.is_file() and ".git" not in path.parts and "__pycache__" not in path.parts:
                tar.add(path, arcname=str(path.relative_to(project_dir)))
    return out

def publish_remote(project_dir: str | Path, name: str, version: str, registry_url: str | None = None, token: str | None = None):
    login = load_login()
    registry_url = (registry_url or login.get("registry") or "http://127.0.0.1:8787").rstrip("/")
    token = token or login.get("token") or "dev-token"

    tarball = make_tarball(project_dir, name, version)
    data = tarball.read_bytes()
    req = urllib.request.Request(
        f"{registry_url}/api/publish?name={urllib.parse.quote(name)}&version={urllib.parse.quote(version)}",
        data=data,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/gzip",
            "X-PyxCore-Sha256": sha256_file(tarball),
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))

def download_remote(name: str, version: str = "latest", registry_url: str | None = None, token: str | None = None, dest: str | Path = ".pyx/packages"):
    login = load_login()
    registry_url = (registry_url or login.get("registry") or "http://127.0.0.1:8787").rstrip("/")
    token = token or login.get("token") or "dev-token"

    req = urllib.request.Request(
        f"{registry_url}/api/download?name={urllib.parse.quote(name)}&version={urllib.parse.quote(version)}",
        headers={"Authorization": f"Bearer {token}"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
        checksum = resp.headers.get("X-PyxCore-Sha256", "")

    actual = hashlib.sha256(data).hexdigest()
    if checksum and checksum != actual:
        raise RuntimeError("assinatura/checksum do pacote inválido")

    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    pkg_dir = dest / name
    if pkg_dir.exists():
        shutil.rmtree(pkg_dir)
    pkg_dir.mkdir(parents=True)

    tmp = Path(tempfile.gettempdir()) / f"{name}-{version}.tar.gz"
    tmp.write_bytes(data)
    with tarfile.open(tmp, "r:gz") as tar:
        tar.extractall(pkg_dir)
    return {"name": name, "version": version, "path": str(pkg_dir), "sha256": actual}

class RegistryHandler(http.server.BaseHTTPRequestHandler):
    server_version = "PyxCoreRegistry/1.0"

    def token_ok(self):
        expected = getattr(self.server, "token", "dev-token")
        auth = self.headers.get("Authorization", "")
        return auth == f"Bearer {expected}"

    def send_json(self, code, payload, headers=None):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if parsed.path == "/api/health":
            return self.send_json(200, {"ok": True, "name": "pyxcore-registry"})

        if not self.token_ok():
            return self.send_json(401, {"error": "token inválido"})

        if parsed.path == "/api/download":
            name = qs.get("name", [""])[0]
            version = qs.get("version", ["latest"])[0]
            root = Path(getattr(self.server, "root", REGISTRY_HOME))
            index_file = root / "index.json"
            index = json.loads(index_file.read_text(encoding="utf-8")) if index_file.exists() else {}
            versions = index.get(name, {})
            if version == "latest":
                if not versions:
                    return self.send_json(404, {"error": "pacote não encontrado"})
                version = sorted(versions.keys())[-1]
            item = versions.get(version)
            if not item:
                return self.send_json(404, {"error": "versão não encontrada"})
            path = root / item["file"]
            data = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/gzip")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-PyxCore-Sha256", item["sha256"])
            self.end_headers()
            self.wfile.write(data)
            return

        if parsed.path == "/api/list":
            root = Path(getattr(self.server, "root", REGISTRY_HOME))
            index_file = root / "index.json"
            index = json.loads(index_file.read_text(encoding="utf-8")) if index_file.exists() else {}
            return self.send_json(200, index)

        return self.send_json(404, {"error": "rota não encontrada"})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        qs = urllib.parse.parse_qs(parsed.query)

        if not self.token_ok():
            return self.send_json(401, {"error": "token inválido"})

        if parsed.path != "/api/publish":
            return self.send_json(404, {"error": "rota não encontrada"})

        name = qs.get("name", [""])[0]
        version = qs.get("version", [""])[0]
        if not name or not version:
            return self.send_json(400, {"error": "name/version obrigatórios"})

        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length)
        checksum = hashlib.sha256(data).hexdigest()

        root = Path(getattr(self.server, "root", REGISTRY_HOME))
        packages = root / "packages"
        packages.mkdir(parents=True, exist_ok=True)
        file_name = f"{name}-{version}.tar.gz"
        (packages / file_name).write_bytes(data)

        index_file = root / "index.json"
        index = json.loads(index_file.read_text(encoding="utf-8")) if index_file.exists() else {}
        index.setdefault(name, {})[version] = {
            "version": version,
            "file": f"packages/{file_name}",
            "sha256": checksum,
        }
        index_file.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")

        return self.send_json(200, {"ok": True, "name": name, "version": version, "sha256": checksum})

def serve_registry(host="127.0.0.1", port=8787, token="dev-token", root: str | Path = REGISTRY_HOME):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    server = http.server.ThreadingHTTPServer((host, int(port)), RegistryHandler)
    server.token = token
    server.root = str(root)
    print(f"PyxCore registry em http://{host}:{port}")
    print(f"token: {token}")
    server.serve_forever()
