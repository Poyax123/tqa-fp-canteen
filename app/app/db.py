import os
import sqlite3
from pathlib import Path

BASE = Path(__file__).parent


def db_path():
    return os.environ.get("CANTEEN_DB", str(BASE / "canteen.db"))


def connect(path=None):
    conn = sqlite3.connect(path or db_path(), timeout=10, isolation_level=None)  # autocommit; we use BEGIN/COMMIT
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_schema(conn):
    conn.executescript((BASE / "schema.sql").read_text())
