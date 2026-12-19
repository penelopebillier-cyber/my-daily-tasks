# My Daily Tasks - User Scenarios

**Application:** a web page where a user keeps a list of daily tasks (title, category, due date, status).
**Users:** students, teachers, or anyone who wants to organise tasks and deadlines.

## Scenario 1 - Planning the day (normal case)

| Step | User action | System response |
|------|-------------|-----------------|
| 1 | Opens `http://203.252.136.17:60001` in a browser. | Shows the form and the list of existing tasks, newest first. |
| 2 | Types the title "Finish Python project", the category "University", chooses the due date 2026-12-05 and clicks **Add Task**. | Checks the input, saves the task in the database and shows the list again. The new task is at the top with the status **Pending**. |
| 3 | When the work is finished, clicks **Complete**. | Sets the task as completed; the status changes to **Completed**. |
| 4 | Later, clicks **Delete** on a task that is no longer needed. | Removes the task from the database and from the list. |

**Result:** the user always sees what is pending and what is done. Tasks are still there when the user comes back later.

## Scenario 2 - Invalid input (exception case)

| Step | User action | System response |
|------|-------------|-----------------|
| 1 | Clicks **Add Task** without a title, or without a due date. | The browser blocks the form and asks to fill the field. |
| 2 | (Request sent directly to the server, without the form.) | The server answers `400 Invalid input: a title and a due date are required.` Nothing is saved. |
| 3 | Types SQL code such as `x'); DROP TABLE tasks;--` or `<script>alert(1)</script>` as a title. | The text is saved as plain data (parameterised query) and shown as plain text (HTML escaping). The table and the page are not damaged. |

**Result:** wrong or dangerous input never damages the data.

## Scenario 3 - Several users at the same time (database case)

Two users add tasks at the same moment. SQLite lets one writer work at a time, and the other waits for its turn, so all tasks are saved. If an operation is interrupted before `COMMIT`, it is cancelled with `ROLLBACK` and the database keeps its previous state.
Demo: `python3 src/demo_db.py concurrent` and `python3 src/demo_db.py rollback`.
