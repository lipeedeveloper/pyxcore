from __future__ import annotations

import socket
import gzip
import base64
import threading
import http.server
import socketserver
import pickle
import logging
import concurrent.futures
from pyxcore.runtime.gc import gc_alloc, gc_get, gc_set, gc_add_root, gc_remove_root, gc_add_ref, gc_collect, gc_stats

import csv
import subprocess
import urllib.request
import urllib.parse
import datetime as _datetime
import hashlib
import json
import math
import os
import platform
import random
import re
import time
from pathlib import Path

def pyx_print(*values):
    print(" ".join(map(str, values)))

def pyx_range(*args):
    return list(range(*map(int, args)))

def push(arr, value):
    arr.append(value)
    return arr

def pop(arr):
    return arr.pop()

def first(arr):
    return arr[0] if arr else None

def last(arr):
    return arr[-1] if arr else None

def contains(container, value):
    return value in container

def keys(obj):
    return list(obj.keys())

def values(obj):
    return list(obj.values())

def get(obj, key, default=None):
    return obj.get(key, default)

def put(obj, key, value):
    obj[key] = value
    return obj

def merge(a, b):
    out = dict(a)
    out.update(dict(b))
    return out

def upper(value):
    return str(value).upper()

def lower(value):
    return str(value).lower()

def trim(value):
    return str(value).strip()

def split(value, sep=" "):
    return str(value).split(sep)

def join(values, sep=""):
    return str(sep).join(map(str, values))

def replace(value, old, new):
    return str(value).replace(str(old), str(new))

def starts_with(value, prefix):
    return str(value).startswith(str(prefix))

def ends_with(value, suffix):
    return str(value).endswith(str(suffix))

def json_stringify(value):
    return json.dumps(value, ensure_ascii=False)

def json_parse(value):
    return json.loads(value)

def fs_read(path):
    return Path(path).read_text(encoding="utf-8")

def fs_write(path, content):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(str(content), encoding="utf-8")
    return True

def fs_exists(path):
    return Path(path).exists()

def fs_delete(path):
    p = Path(path)
    if p.exists():
        p.unlink()
        return True
    return False

def path_join(*parts):
    return str(Path(*map(str, parts)))

def env(name, default=None):
    return os.environ.get(str(name), default)

def clock():
    return time.time()

def now():
    return int(time.time())

def date_now():
    return _datetime.datetime.now().isoformat(timespec="seconds")

def randint(a, b):
    return random.randint(int(a), int(b))

def system_info():
    return {
        "system": platform.system(),
        "release": platform.release(),
        "python": platform.python_version(),
    }

def pyx_sort(values):
    return sorted(values)

def pyx_reverse(values):
    return list(reversed(values))

def regex_match(pattern, value):
    return re.search(str(pattern), str(value)) is not None

def regex_replace(pattern, repl, value):
    return re.sub(str(pattern), str(repl), str(value))

def sha256(value):
    return hashlib.sha256(str(value).encode("utf-8")).hexdigest()


def csv_read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def csv_write(path, rows):
    rows = list(rows)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        Path(path).write_text("", encoding="utf-8")
        return True
    fields = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    return True

def log_info(message):
    print("[info] " + str(message))
    return True

def log_error(message):
    print("[error] " + str(message))
    return True

def proc_run(command):
    result = subprocess.run(str(command), shell=True, capture_output=True, text=True)
    return {"code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}

def config_read(path):
    text = Path(path).read_text(encoding="utf-8")
    data = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data

def config_write(path, data):
    lines = [f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in data.items()]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    return True


def http_get(url):
    with urllib.request.urlopen(str(url), timeout=10) as response:
        return response.read().decode("utf-8")

def url_encode(value):
    return urllib.parse.quote_plus(str(value))

def path_dirname(path):
    return str(Path(path).parent)

def path_basename(path):
    return Path(path).name

def path_ext(path):
    return Path(path).suffix

def list_dir(path):
    return [p.name for p in Path(path).iterdir()]

def toml_read(path):
    return config_read(path)

def toml_write(path, data):
    return config_write(path, data)

def yaml_read(path):
    # Parser YAML mínimo: chave: valor
    data = {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        k, v = line.split(":", 1)
        data[k.strip()] = v.strip().strip('"').strip("'")
    return data

def yaml_write(path, data):
    lines = [f"{k}: {v}" for k, v in data.items()]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    return True

def assert_eq(a, b, message="assert_eq failed"):
    if a != b:
        raise AssertionError(str(message) + f": {a!r} != {b!r}")
    return True


_TASK_POOL = concurrent.futures.ThreadPoolExecutor(max_workers=8)
_TASKS = {}

def http_post(url, body="", content_type="text/plain"):
    data = str(body).encode("utf-8")
    req = urllib.request.Request(str(url), data=data, method="POST", headers={"Content-Type": str(content_type)})
    with urllib.request.urlopen(req, timeout=15) as response:
        return response.read().decode("utf-8")

def http_server_static(directory=".", host="127.0.0.1", port=8080):
    directory = str(directory)
    handler = lambda *args, **kwargs: http.server.SimpleHTTPRequestHandler(*args, directory=directory, **kwargs)
    server = socketserver.ThreadingTCPServer((str(host), int(port)), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return {"host": host, "port": int(port), "directory": directory}

def task_run(fn_name, *args):
    # Runtime-safe task placeholder: runs built-in callable if received.
    if callable(fn_name):
        future = _TASK_POOL.submit(fn_name, *args)
        ident = str(id(future))
        _TASKS[ident] = future
        return ident
    return ""

def task_done(task_id):
    task = _TASKS.get(str(task_id))
    return bool(task and task.done())

def task_result(task_id):
    task = _TASKS.get(str(task_id))
    if not task:
        return None
    return task.result()

def thread_sleep(seconds):
    time.sleep(float(seconds))
    return True

def socket_tcp_connect(host, port):
    s = socket.create_connection((str(host), int(port)), timeout=10)
    ident = gc_alloc(s, root=True)
    return ident

def socket_send(sock_id, data):
    s = gc_get(int(sock_id))
    s.sendall(str(data).encode("utf-8"))
    return True

def socket_recv(sock_id, size=4096):
    s = gc_get(int(sock_id))
    return s.recv(int(size)).decode("utf-8", errors="replace")

def socket_close(sock_id):
    s = gc_get(int(sock_id))
    s.close()
    gc_remove_root(int(sock_id))
    return True

def gzip_compress(value):
    return base64.b64encode(gzip.compress(str(value).encode("utf-8"))).decode("ascii")

def gzip_decompress(value):
    return gzip.decompress(base64.b64decode(str(value))).decode("utf-8")

def serialize(value):
    return base64.b64encode(pickle.dumps(value)).decode("ascii")

def deserialize(value):
    return pickle.loads(base64.b64decode(str(value)))

def log_debug(message):
    logging.basicConfig(level=logging.DEBUG)
    logging.debug(str(message))
    return True

def log_warn(message):
    logging.basicConfig(level=logging.INFO)
    logging.warning(str(message))
    return True

def assert_true(value, message="assert_true failed"):
    if not value:
        raise AssertionError(str(message))
    return True

def assert_ne(a, b, message="assert_ne failed"):
    if a == b:
        raise AssertionError(str(message))
    return True

def stdlib():
    return {
        "print": pyx_print,
        "println": pyx_print,

        "len": len,
        "str": str,
        "int": int,
        "float": float,
        "bool": bool,
        "type": lambda x: type(x).__name__,

        "range": pyx_range,
        "push": push,
        "pop": pop,
        "first": first,
        "last": last,
        "contains": contains,

        "keys": keys,
        "values": values,
        "get": get,
        "put": put,
        "merge": merge,

        "upper": upper,
        "lower": lower,
        "trim": trim,
        "split": split,
        "join": join,
        "replace": replace,
        "starts_with": starts_with,
        "ends_with": ends_with,

        "json_stringify": json_stringify,
        "json_parse": json_parse,

        "fs_read": fs_read,
        "fs_write": fs_write,
        "fs_exists": fs_exists,
        "fs_delete": fs_delete,
        "path_join": path_join,

        "env": env,
        "clock": clock,
        "now": now,
        "date_now": date_now,
        "randint": randint,
        "system_info": system_info,

        "sqrt": math.sqrt,
        "pow": pow,
        "abs": abs,
        "floor": math.floor,
        "ceil": math.ceil,
        "round": round,
        "sum": sum,
        "min": min,
        "max": max,
        "sort": pyx_sort,
        "reverse": pyx_reverse,

        "regex_match": regex_match,
        "regex_replace": regex_replace,
        "sha256": sha256,

        "csv_read": csv_read,
        "csv_write": csv_write,
        "log_info": log_info,
        "log_error": log_error,
        "proc_run": proc_run,
        "config_read": config_read,
        "config_write": config_write,
        "http_get": http_get,
        "url_encode": url_encode,
        "path_dirname": path_dirname,
        "path_basename": path_basename,
        "path_ext": path_ext,
        "list_dir": list_dir,
        "toml_read": toml_read,
        "toml_write": toml_write,
        "yaml_read": yaml_read,
        "yaml_write": yaml_write,
        "assert_eq": assert_eq,
        "gc_alloc": gc_alloc,
        "gc_get": gc_get,
        "gc_set": gc_set,
        "gc_add_root": gc_add_root,
        "gc_remove_root": gc_remove_root,
        "gc_add_ref": gc_add_ref,
        "gc_collect": gc_collect,
        "gc_stats": gc_stats,
        "http_post": http_post,
        "http_server_static": http_server_static,
        "task_run": task_run,
        "task_done": task_done,
        "task_result": task_result,
        "thread_sleep": thread_sleep,
        "socket_tcp_connect": socket_tcp_connect,
        "socket_send": socket_send,
        "socket_recv": socket_recv,
        "socket_close": socket_close,
        "gzip_compress": gzip_compress,
        "gzip_decompress": gzip_decompress,
        "serialize": serialize,
        "deserialize": deserialize,
        "log_debug": log_debug,
        "log_warn": log_warn,
        "assert_true": assert_true,
        "assert_ne": assert_ne,
    }
