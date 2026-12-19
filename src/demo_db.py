"""Demo of the database situations: concurrent writes and rollback.

Usage (from the repository root):
    python3 src/demo_db.py concurrent
    python3 src/demo_db.py rollback
"""
import os
import sqlite3
import sys
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("DB_PATH", os.path.join(BASE_DIR, "..", "project_database.db"))
SCHEMA = os.path.join(BASE_DIR, "..", "sql", "schema.sql")
DEMO_CATEGORY = "demo"


def ensure_schema():
    conn = sqlite3.connect(DB)
    with open(SCHEMA, encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.close()


def count():
    conn = sqlite3.connect(DB)
    n = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    conn.close()
    return n


def run_concurrent(threads=2, each=100):
    """Several users add tasks at the same time. Returns (before, after, errors)."""
    ensure_schema()
    before = count()
    errors = []

    def worker(n):
        try:
            conn = sqlite3.connect(DB, timeout=30)
            for i in range(each):
                conn.execute(
                    "INSERT INTO tasks (title, category, due_date) VALUES (?, ?, ?)",
                    (f"demo {n}-{i}", DEMO_CATEGORY, "2026-12-31"),
                )
                conn.commit()
            conn.close()
        except Exception as exc:  # report any error (for example "database is locked")
            errors.append(repr(exc))

    pool = [threading.Thread(target=worker, args=(n,)) for n in range(threads)]
    for t in pool:
        t.start()
    for t in pool:
        t.join()
    after = count()

    conn = sqlite3.connect(DB)  # clean up the demo rows
    conn.execute("DELETE FROM tasks WHERE category = ?", (DEMO_CATEGORY,))
    conn.commit()
    conn.close()
    return before, after, errors


def run_rollback():
    """A two-step operation is interrupted in the middle. Returns (before, inside, after)."""
    ensure_schema()
    before = count()
    conn = sqlite3.connect(DB, timeout=30)
    inside = None
    try:
        conn.execute("INSERT INTO tasks (title, category, due_date) VALUES (?, ?, ?)",
                     ("step 1", DEMO_CATEGORY, "2026-12-31"))
        conn.execute("INSERT INTO tasks (title, category, due_date) VALUES (?, ?, ?)",
                     ("step 2", DEMO_CATEGORY, "2026-12-31"))
        inside = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
        raise RuntimeError("simulated interruption before COMMIT")
    except RuntimeError:
        conn.rollback()
    finally:
        conn.close()
    return before, inside, count()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "concurrent":
        b, a, errs = run_concurrent()
        print(f"Tasks before: {b}")
        print(f"Tasks after 2 users added 100 tasks each at the same time: {a}")
        print(f"Errors: {errs if errs else 'none'}")
        print("OK" if a == b + 200 and not errs else "PROBLEM")
    elif mode == "rollback":
        b, inside, a = run_rollback()
        print(f"Tasks before: {b}")
        print(f"Tasks inside the unfinished transaction: {inside}")
        print(f"Tasks after the interruption and ROLLBACK: {a}")
        print("OK" if a == b else "PROBLEM")
    else:
        print("Usage: python3 src/demo_db.py concurrent | rollback")
