"""The only file that talks to the database engine."""
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
DEFAULT_PATH = HERE / "reviews.db"


def connect(path=DEFAULT_PATH):
    """Open the database, creating the file and tables if they don't exist."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript((HERE / "schema.sql").read_text(encoding="utf-8"))
    return db


def get_or_create(db, table, id_column, key: dict, extra: dict | None = None) -> int:
    """ID of the row matching `key`; adds the row, or refreshes its `extra` values."""
    where = " AND ".join(f"{column} = ?" for column in key)
    row = db.execute(f"SELECT {id_column} FROM {table} WHERE {where}", list(key.values())).fetchone()
    extra = extra or {}
    if row is None:
        values = {**key, **extra}
        return db.execute(f"INSERT INTO {table} ({', '.join(values)}) VALUES ({', '.join('?' * len(values))})",
                          list(values.values())).lastrowid
    if extra:
        db.execute(f"UPDATE {table} SET {', '.join(f'{c} = ?' for c in extra)} WHERE {id_column} = ?",
                   [*extra.values(), row[0]])
    return row[0]


def upsert(db, table, rows: list[dict], key: tuple):
    """Insert rows; if a row with the same key exists, update it instead."""
    if not rows:
        return
    columns = list(rows[0])
    updates = ", ".join(f"{c} = excluded.{c}" for c in columns if c not in key)
    db.executemany(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(':' + c for c in columns)}) "
                   f"ON CONFLICT ({', '.join(key)}) DO UPDATE SET {updates}", rows)
