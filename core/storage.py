"""Lightweight JSONL storage utilities."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Iterable, List

from . import config


def _ensure(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

def _table_for(path: Path) -> str:
    # Derive a safe table name from the filename.
    return path.stem.replace("-", "_")


def _sqlite_conn() -> sqlite3.Connection:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn


def _init_table(conn: sqlite3.Connection, table: str) -> None:
    conn.execute(f"CREATE TABLE IF NOT EXISTS {table} (id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL)")


def append_jsonl(path: Path, obj: dict) -> None:
    if config.USE_SQLITE:
        table = _table_for(path)
        with _sqlite_conn() as conn:
            _init_table(conn, table)
            conn.execute(f"INSERT INTO {table} (data) VALUES (?)", (json.dumps(obj),))
            conn.commit()
        return
    _ensure(path)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj) + "\n")


def read_jsonl(path: Path) -> List[dict]:
    if config.USE_SQLITE:
        table = _table_for(path)
        with _sqlite_conn() as conn:
            _init_table(conn, table)
            rows = conn.execute(f"SELECT data FROM {table} ORDER BY id ASC").fetchall()
            return [json.loads(r[0]) for r in rows]
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def read_tail(path: Path, n: int = 50) -> List[dict]:
    if config.USE_SQLITE:
        table = _table_for(path)
        with _sqlite_conn() as conn:
            _init_table(conn, table)
            rows = conn.execute(
                f"SELECT data FROM {table} ORDER BY id DESC LIMIT ?", (n,)
            ).fetchall()
            items = [json.loads(r[0]) for r in rows]
            return list(reversed(items))
    items = read_jsonl(path)
    return items[-n:]


def write_bulk(path: Path, items: Iterable[dict]) -> None:
    if config.USE_SQLITE:
        table = _table_for(path)
        with _sqlite_conn() as conn:
            _init_table(conn, table)
            conn.execute(f"DELETE FROM {table}")
            conn.executemany(
                f"INSERT INTO {table} (data) VALUES (?)",
                [(json.dumps(item),) for item in items],
            )
            conn.commit()
        return
    _ensure(path)
    with path.open("w", encoding="utf-8") as f:
        for item in items:
            f.write(json.dumps(item) + "\n")
