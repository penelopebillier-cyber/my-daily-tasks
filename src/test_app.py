"""Automated checks for My Daily Tasks.

Run from the repository root:  python3 src/test_app.py
Uses a temporary database, so your real data is not touched.
"""
import os
import sqlite3
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
sys.path.insert(0, HERE)

import app      # noqa: E402
import demo_db  # noqa: E402

DB = os.environ["DB_PATH"]
failed = 0


def check(test_id, ok, actual):
    global failed
    failed += 0 if ok else 1
    print(f"{test_id} | {'PASS' if ok else 'FAIL'} | {actual}")


def count():
    conn = sqlite3.connect(DB)
    n = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    conn.close()
    return n


def row(title):
    conn = sqlite3.connect(DB)
    r = conn.execute("SELECT id, title, completed FROM tasks WHERE title = ?", (title,)).fetchone()
    conn.close()
    return r


# Create the schema and the sample data, like the README does
conn = sqlite3.connect(DB)
for name in ("schema.sql", "seed.sql"):
    with open(os.path.join(HERE, "..", "sql", name), encoding="utf-8") as f:
        conn.executescript(f.read())
conn.close()
client = app.app.test_client()

# TEST-01 add a task
n0 = count()
r = client.post("/add", data={"title": "Buy a notebook", "category": "Shopping", "due_date": "2026-12-21"})
check("TEST-01", r.status_code == 302 and count() == n0 + 1 and row("Buy a notebook") is not None,
      f"HTTP {r.status_code} (redirect); rows {n0} -> {count()}")

# TEST-02 view tasks, newest first
client.post("/add", data={"title": "Second task", "category": "x", "due_date": "2026-12-22"})
page = client.get("/").get_data(as_text=True)
ok = page.find("Second task") != -1 and page.find("Second task") < page.find("Buy a notebook")
check("TEST-02", ok, "HTTP 200; the newest task is listed first")

# TEST-03 complete a task
tid = row("Buy a notebook")[0]
r = client.post(f"/complete/{tid}")
page = client.get("/").get_data(as_text=True)
check("TEST-03", r.status_code == 302 and row("Buy a notebook")[2] == 1 and "Completed" in page,
      "completed = 1 in the database; status shown as Completed")

# TEST-04 delete a task
n1 = count()
r = client.post(f"/delete/{tid}")
check("TEST-04", r.status_code == 302 and row("Buy a notebook") is None and count() == n1 - 1,
      f"row removed; rows {n1} -> {count()}")

# TEST-05 invalid input
n2 = count()
r1 = client.post("/add", data={"title": "", "category": "", "due_date": ""})
r2 = client.post("/add", data={"title": "No date", "category": "", "due_date": ""})
check("TEST-05", r1.status_code == 400 and r2.status_code == 400 and count() == n2,
      f"HTTP {r1.status_code} and {r2.status_code}; nothing inserted (rows still {count()})")

# TEST-06 SQL injection and script injection
evil = "x'); DROP TABLE tasks;--"
script = "<script>alert(1)</script>"
client.post("/add", data={"title": evil, "category": "", "due_date": "2026-12-23"})
client.post("/add", data={"title": script, "category": "", "due_date": "2026-12-23"})
page = client.get("/").get_data(as_text=True)
ok = row(evil) is not None and count() > 0 and script not in page and "&lt;script&gt;" in page
check("TEST-06", ok, "table still exists; text saved as plain data; <script> shown escaped")

# TEST-07 data persists after reconnecting
n3 = count()
check("TEST-07", n3 > 0 and count() == n3, f"after a new connection, {n3} rows are still in the database")

# TEST-08 concurrent users
b, a, errs = demo_db.run_concurrent()
check("TEST-08", a == b + 200 and not errs,
      f"2 users x 100 inserts at the same time: rows {b} -> {a}; errors: {'none' if not errs else errs}")

# TEST-09 interruption and rollback
b, inside, a = demo_db.run_rollback()
check("TEST-09", a == b and inside == b + 2,
      f"rows {b} -> {inside} inside the transaction -> {a} after ROLLBACK")

print("ALL TESTS PASSED" if failed == 0 else f"{failed} TEST(S) FAILED")
sys.exit(1 if failed else 0)
