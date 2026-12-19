# My Daily Tasks

A small web app to organise daily tasks. You can add a task (title, category, due date), mark it as completed and delete it. Built with Python, Flask and SQLite, and hosted on the school server.

- **Live site:** http://203.252.136.17:60001
- **Demo video:** https://drive.google.com/file/d/1AHWW-dyciqhDNXgyarBZHLMuIOpbDHcg/view?usp=sharing

## Runtime environment

- Language: Python 3 (tested with 3.12; 3.10 or newer works)
- Web framework: Flask (see `src/requirements.txt`)
- Database: SQLite (one file, `project_database.db`; no server and no password needed)

> Note: the project uses SQLite instead of PostgreSQL 16.

## How to run

From the root of the repository:

```bash
# 1. Create a virtual environment and install the libraries
python3 -m venv .venv
source .venv/bin/activate
pip install -r src/requirements.txt

# 2. Create the schema
sqlite3 project_database.db < sql/schema.sql

# 3. Load the initial data
sqlite3 project_database.db < sql/seed.sql

# 4. Connection settings (optional: the defaults already work)
cp .env.example .env

# 5. Run the program
flask --app src/app run --host 0.0.0.0 --port 60001
```

Then open http://localhost:60001 (on your own computer) or http://SERVER_IP:60001 (on a server). Stop the app with `Ctrl + C`.

## How to run each demo situation

Open a second terminal in the repository root (with the virtual environment active).

1. **Normal run and result verification:** open the site, add a task, click **Complete**, then **Delete**. Check the database after each step:
   ```bash
   sqlite3 project_database.db "SELECT * FROM tasks;"
   ```
2. **Concurrent transactions:** two users add 100 tasks each at the same time. All 200 rows must be saved, with no error (the demo rows are removed at the end):
   ```bash
   python3 src/demo_db.py concurrent
   ```
3. **Invalid input:** in the browser, try to add a task without a title. To test the server directly:
   ```bash
   curl -i -X POST -d "title=&due_date=" http://localhost:60001/add
   ```
   The server answers `400 Invalid input` and saves nothing.
4. **Interruption during execution and rollback:** a two-step operation is stopped before `COMMIT`. The database must return to its previous state:
   ```bash
   python3 src/demo_db.py rollback
   ```

## Automated tests

```bash
python3 src/test_app.py
```

It uses a temporary database (your data is not touched) and prints the result of 9 tests (TEST-01 to TEST-09), the same ones as in `docs/dailytasks_spec.xlsx` and the report.

## Repository structure

```
README.md
docs/
  dailytasks_user-scenario.md   user scenarios
  dailytasks_erd.pdf            ERD
  dailytasks_spec.xlsx          requirements, features, functions, queries, tests
  dailytasks_report.tex / .pdf  final report (compile with XeLaTeX)
  usecase.png, sequence.png, erd.pdf   figures used in the report
sql/       schema.sql, seed.sql
src/       app.py, demo_db.py, test_app.py, requirements.txt
slides/    presentation slides (PDF and PowerPoint)
.env.example
.gitignore
```
