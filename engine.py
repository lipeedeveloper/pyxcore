from __future__ import annotations

import sqlite3
from pathlib import Path

class PyxDatabase:
    def __init__(self, path: str = "pyxcore.db"):
        self.path = Path(path)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row

    def exec(self, query: str):
        cur = self.conn.cursor()
        cur.executescript(query)
        self.conn.commit()
        return True

    def query(self, query: str):
        cur = self.conn.cursor()
        cur.execute(query)
        rows = cur.fetchall()
        return [dict(row) for row in rows]

    def close(self):
        self.conn.close()

_DEFAULT_DB = PyxDatabase(":memory:")

def db_open(path="pyxcore.db"):
    return PyxDatabase(path)

def db_exec(query):
    return _DEFAULT_DB.exec(query)

def db_query(query):
    return _DEFAULT_DB.query(query)

def sql(query):
    q = query.strip().lower()
    if q.startswith("select") or q.startswith("pragma"):
        return db_query(query)
    return db_exec(query)
