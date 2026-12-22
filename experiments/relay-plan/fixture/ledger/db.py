import importlib
import pkgutil
import sqlite3

from . import migrations


def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def migrate(conn, target=None):
    conn.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name TEXT PRIMARY KEY)")
    done = {r["name"] for r in conn.execute("SELECT name FROM schema_migrations")}
    for name in sorted(m.name for m in pkgutil.iter_modules(migrations.__path__)):
        if target and name > target:
            break
        if name in done:
            continue
        importlib.import_module(f"{migrations.__name__}.{name}").up(conn)
        conn.execute("INSERT INTO schema_migrations VALUES (?)", (name,))
        conn.commit()
