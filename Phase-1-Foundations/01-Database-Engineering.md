# Topic 01 — Databases for Application Developers

> **Phase 1 — Engineering Foundations · Topic 1 of 13 · Days 1–3 of the 30-day plan**
> **Running application:** *StudyHub*, a university productivity platform (users, projects, tasks).
> **Time:** about 27 hours over 3 days (see the schedule in Section C.0).

**How to use this lesson.** It is interactive. Whenever you see **🛑 STOP**, close the page and answer in your own words (in your notes, or send it to me). Guessing wrong is useful; it shows me what to explain better. Code blocks are real files in `code/topic-01/`, and I ran every one of them before giving it to you.

**Labels used everywhere in this curriculum:**
**ESSENTIAL** = must understand and be able to apply · **USEFUL** = understand and recognize · **ADVANCED** = know the basic idea; study deeply later.

---

## A. What we are learning and why it matters

Almost every application is a screen plus a *memory*. When a student logs in tomorrow, StudyHub must still remember their projects and tasks. That memory is a **database**.

By the end of Topic 01 you should be able to:
1. Design the tables for a small application and explain each choice.
2. Write the SQL for create / read / update / delete without copy-pasting.
3. Connect Python to a database safely.
4. Review AI-written database code and spot the dangerous parts.

You are **not** expected to master database internals this month. Those are in the *Optional ADVANCED awareness* section and in `Optional-Deep-Dives/`.

## B. Prerequisites

You should already be comfortable with: Python functions, lists/dicts/tuples, and running scripts from a terminal.
Quick check (30 seconds): `python -c "import sqlite3; print(sqlite3.sqlite_version)"` prints a version number. If so, you need nothing else. Optional but helpful: **DB Browser for SQLite** (free GUI, https://sqlitebrowser.org/) to *see* your tables.

> **Why SQLite?** It is a real SQL database that lives in one file and ships with Python, so there is nothing to install. The SQL you learn transfers almost unchanged to PostgreSQL, which you will use later in real deployments.

---

## C. Core concepts in simple language

### C.0 Your 3-day schedule (about 9 hours/day)

| Block | Day 1 (Part 1) | Day 2 (Part 2) | Day 3 (Part 3) |
|---|---|---|---|
| 2 h Concept learning | Part 1 below + SQLBolt lessons 1–4 | Part 2 below + SQLBolt joins/NULL lessons | Part 3 below + Python `sqlite3` tutorial |
| 2 h Guided implementation | Run and modify `part1_crud.py` | Run and modify `part2_schema.py` | Run and modify `part3_app.py` |
| 2–3 h Independent building | Exercises 1–3 (task list in a database) | Exercises 4–6 (StudyHub schema from scratch) | Section J task (the real-world task) |
| 1 h AI-assisted practice | Prompt AI for CRUD; review it (Section G) | Ask AI to review *your* schema | Spot-the-bug exercise + AI-generated tests |
| 1 h Revision + assessment | Answer K1–K2 | Answer K3–K5 | Answer K6–K8; full self-check (Section M) |

Take real breaks (10 minutes per hour of focused work, plus a proper lunch). Day 3 ends with the Topic 01 assessment.

---

### PART 1 · Day 1 · Storing and changing data
*New concepts: 4 (table, primary key, CRUD in SQL, filtering and sorting)*

#### Concept 1 — Table, row, column **[ESSENTIAL]**

**The problem.** Imagine your tasks live in a text file, one per line. To find "tasks due this week" you read every line. If two programs edit the file at the same moment, lines get mixed up. If someone types a date as "next Friday", nothing stops them.

**Mental model.** A database table is like a spreadsheet with strict rules. Each **column** has a name and a kind of data (text, number). Each **row** is one record (one task). The database refuses rows that break the rules.

| id | title | done | due_date |
|---|---|---|---|
| 1 | Read chapter 3 | 0 | 2026-12-24 |
| 2 | Finish ML assignment | 0 | 2026-12-22 |

**Terms.** *Database*: the whole collection. *Table*: one kind of thing (tasks). *Row* (also *record*): one item. *Column* (also *field*): one property. *Schema*: the description of all tables and columns.

**In StudyHub.** The tasks screen is literally a `SELECT` over the `tasks` table.

#### Concept 2 — Primary key **[ESSENTIAL]**

**The problem.** Two tasks can both be called "Homework". How do you say *which one* you mean when you mark one as done?

**Mental model.** Give every row an ID card number that never repeats and never changes. That number is the **primary key** (PK). Everything else (updates, deletes, links between tables) refers to rows by this number.

**In code.** `id INTEGER PRIMARY KEY`. In SQLite (and most databases) the database assigns the next number for you.

#### Concept 3 — CRUD: the four things apps do **[ESSENTIAL]**

Nearly every feature in nearly every app is one of four actions:

| Action | SQL command | StudyHub example |
|---|---|---|
| **C**reate | `INSERT` | A student adds a task |
| **R**ead | `SELECT` | The task list loads |
| **U**pdate | `UPDATE` | A task is marked done |
| **D**elete | `DELETE` | A task is removed |

**Terms.** *SQL* (Structured Query Language) is the language you use to talk to the database. It is *declarative*: you say **what** you want ("tasks due before Friday"), not **how** to loop through rows.

#### Concept 4 — Filtering and sorting: `WHERE` and `ORDER BY` **[ESSENTIAL]**

`WHERE` picks *which rows*; `ORDER BY` picks the order; `LIMIT` caps how many. Without `ORDER BY`, the order of results is **not guaranteed**.

**The #1 beginner disaster:** `UPDATE` or `DELETE` **without** `WHERE` changes or removes *every* row. Always write the `WHERE` first.

**A subtle one: `NULL`.** `NULL` means "unknown / no value". It is not zero and not an empty string. `due_date = NULL` never matches anything; write `due_date IS NULL`.

> **🛑 STOP 1.** In your own words: (a) What is the difference between a *row* and a *column*? (b) Why can't we use the task title as the primary key? (c) What does `DELETE FROM tasks;` do?

#### Part 1 — Implementation

```python
# part1_crud.py: CRUD on one table, using Python's built-in sqlite3
import sqlite3

con = sqlite3.connect(":memory:")  # a throwaway database that lives in RAM
cur = con.cursor()                 # the cursor is the object that runs SQL

# 1. Define the table (the "shape" of our data)
cur.execute("""
    CREATE TABLE tasks (
        id       INTEGER PRIMARY KEY,           -- unique number for each row
        title    TEXT    NOT NULL,              -- must always have a title
        done     INTEGER NOT NULL DEFAULT 0,    -- 0 = not done, 1 = done
        due_date TEXT                           -- optional (can be NULL)
    )
""")

# 2. CREATE: add rows. The ? marks are placeholders; the values travel separately.
cur.execute("INSERT INTO tasks (title, due_date) VALUES (?, ?)", ("Read chapter 3", "2026-12-24"))
cur.executemany(
    "INSERT INTO tasks (title, due_date) VALUES (?, ?)",
    [("Finish ML assignment", "2026-12-22"), ("Email supervisor", None), ("Buy a notebook", "2026-12-30")],
)
con.commit()  # make the changes permanent

# 3. READ: get rows back
print("All tasks:")
for row in cur.execute("SELECT id, title, done, due_date FROM tasks"):
    print("  ", row)

print("Tasks with a due date, soonest first:")
for row in cur.execute("SELECT title, due_date FROM tasks WHERE due_date IS NOT NULL ORDER BY due_date"):
    print("  ", row)

# 4. UPDATE: change existing rows (WHERE decides WHICH rows)
cur.execute("UPDATE tasks SET done = 1 WHERE id = ?", (2,))
print("rows changed by update:", cur.rowcount)

# 5. DELETE: remove rows (WHERE again!)
cur.execute("DELETE FROM tasks WHERE title = ?", ("Buy a notebook",))
con.commit()

print("Open tasks now:", cur.execute("SELECT COUNT(*) FROM tasks WHERE done = 0").fetchone()[0])
con.close()
```
*(File: `code/topic-01/part1_crud.py`)*

**What to notice (the important lines):**
- `CREATE TABLE ... NOT NULL`: the database itself refuses a task without a title.
- `?` placeholders: the SQL text and the values travel separately. This is what protects you from SQL injection (Concept 11). **Never** build SQL with f-strings and user input.
- `con.commit()`: changes are only *temporary* until you commit. Forgetting this is the most common "my data disappeared" bug.
- `WHERE id = ?` on `UPDATE`/`DELETE`: it decides *which* row. `cur.rowcount` tells you how many rows were affected, so you can detect "that task doesn't exist".

---

### PART 2 · Day 2 · Connecting data: relationships, rules, joins
*New concepts: 4 (foreign keys & relationships, many-to-many, constraints, joins)*

#### Concept 5 — Relationships and foreign keys **[ESSENTIAL]**

**The problem.** Each task belongs to a project. You could copy the project name onto every task row: "Capstone Team", "Capstone Team", "Capstone Team". Then a rename means editing hundreds of rows, and one typo ("Capstone Tean") creates a ghost project.

**Mental model.** Store each fact **once**, and point to it. A task stores `project_id = 1`, a pointer to row 1 in `projects`. That pointer column is a **foreign key** (FK). This rule of thumb ("store each fact in one place") is the heart of good database design and is called **normalization**; you will learn the formal version later.

**Terms.** *One-to-many*: one project has many tasks; the FK lives on the "many" side (`tasks.project_id`). *Orphan row*: a task pointing to a project that doesn't exist. A foreign key constraint prevents orphans.

#### Concept 6 — Many-to-many with a junction table **[ESSENTIAL]**

**The problem.** A project has many members, and a user belongs to many projects. Where does the FK go? Neither table can hold it.

**Mental model.** Create a third table whose rows are *pairs*: "user 2 is in project 1". It is called a **junction table** (here `project_members`). Its primary key is the *pair* (`project_id`, `user_id`), which also prevents adding the same person twice.

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
    USERS ||--o{ PROJECT_MEMBERS : "is member via"
    PROJECTS ||--o{ PROJECT_MEMBERS : has
    PROJECTS ||--o{ TASKS : contains
    USERS ||--o{ TASKS : "assigned to"
    USERS {
        int id PK
        text email UK
        text display_name
        text password_hash
    }
    PROJECTS {
        int id PK
        text name
        int owner_id FK
    }
    PROJECT_MEMBERS {
        int project_id PK
        int user_id PK
    }
    TASKS {
        int id PK
        int project_id FK
        text title
        text status
        int assignee_id FK
        text due_date
    }
```
Read `||--o{` as "exactly one on the left, zero or many on the right".

#### Concept 7 — Constraints: rules the database enforces **[ESSENTIAL]**

**The problem.** Your Python code checks that emails are unique. But two sign-ups arrive at the same millisecond; both pass the check; both are saved. Code-level checks can be beaten by timing and by bugs.

**Mental model.** Put the rule **in the database**, which is the one place every code path goes through.

| Constraint | Rule | StudyHub use |
|---|---|---|
| `PRIMARY KEY` | unique ID | `users.id` |
| `NOT NULL` | value required | `tasks.title` |
| `UNIQUE` | no duplicates | `users.email` |
| `FOREIGN KEY` | must point to a real row | `tasks.project_id` |
| `CHECK` | custom rule | `status IN ('todo','doing','done')` |
| `DEFAULT` | value if omitted | `status = 'todo'` |

Your app still checks input to give *friendly messages*, but the database is the **last line of defence**.

#### Concept 8 — Joins: reassembling related data **[ESSENTIAL]**

**The problem.** The tasks table says `project_id = 1, assignee_id = 2`. The UI must show "Capstone Team — assigned to Bruno".

**Mental model.** A `JOIN` lines up rows from two tables where a condition matches (`ON t.project_id = p.id`).
- `JOIN` (inner join): only rows that match on both sides.
- `LEFT JOIN`: keep *all* rows from the left table even when there's no match (unassigned tasks show `NULL` for the assignee).

Also learn two helpers: `GROUP BY` + `COUNT` (summaries like "tasks per status").

> **🛑 STOP 2.** (a) A student deletes their account but they still own a project. What should happen, and which constraint/rule decides that? (b) Why is a junction table needed for project members? (c) You do an inner `JOIN` between tasks and users on assignee, and unassigned tasks vanish from the page. Why, and what is the fix?

#### Part 2 — Implementation

```python
# part2_schema.py: StudyHub schema with relationships, constraints, and joins
import sqlite3

SCHEMA = """
CREATE TABLE users (
    id            INTEGER PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    display_name  TEXT NOT NULL,
    password_hash TEXT NOT NULL          -- never the real password (Topic 03)
);
CREATE TABLE projects (
    id       INTEGER PRIMARY KEY,
    name     TEXT NOT NULL,
    owner_id INTEGER NOT NULL REFERENCES users(id)
);
CREATE TABLE project_members (           -- links users <-> projects (many-to-many)
    project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    user_id    INTEGER NOT NULL REFERENCES users(id),
    PRIMARY KEY (project_id, user_id)
);
CREATE TABLE tasks (
    id          INTEGER PRIMARY KEY,
    project_id  INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    title       TEXT NOT NULL,
    status      TEXT NOT NULL DEFAULT 'todo' CHECK (status IN ('todo', 'doing', 'done')),
    assignee_id INTEGER REFERENCES users(id),   -- nullable: a task may be unassigned
    due_date    TEXT
);
"""

con = sqlite3.connect(":memory:")
con.execute("PRAGMA foreign_keys = ON")   # SQLite only enforces relationships if you ask, every connection
con.row_factory = sqlite3.Row             # lets us read columns by name
con.executescript(SCHEMA)

with con:  # one transaction: all inserts succeed, or none do
    con.executemany("INSERT INTO users (email, display_name, password_hash) VALUES (?, ?, ?)", [
        ("aisha@uni.ac.kr", "Aisha", "hash-placeholder"),
        ("bruno@uni.ac.kr", "Bruno", "hash-placeholder"),
        ("chen@uni.ac.kr",  "Chen",  "hash-placeholder"),
    ])
    con.execute("INSERT INTO projects (name, owner_id) VALUES (?, ?)", ("Capstone Team", 1))
    con.executemany("INSERT INTO project_members (project_id, user_id) VALUES (?, ?)", [(1, 1), (1, 2)])
    con.executemany(
        "INSERT INTO tasks (project_id, title, status, assignee_id, due_date) VALUES (?, ?, ?, ?, ?)",
        [(1, "Write proposal", "done", 1, "2026-12-15"),
         (1, "Design database", "doing", 2, "2026-12-22"),
         (1, "Make slides", "todo", None, "2026-12-28")],
    )

def show(title, sql):
    print(f"\n--- {title}")
    for r in con.execute(sql):
        print("  ", dict(r))

# JOIN: combine tables using the relationship. LEFT JOIN keeps unassigned tasks.
show("tasks with project and assignee", """
    SELECT t.title, t.status, p.name AS project, u.display_name AS assignee
    FROM tasks t
    JOIN projects p ON p.id = t.project_id
    LEFT JOIN users u ON u.id = t.assignee_id
    ORDER BY t.id
""")

# GROUP BY: summarize
show("task count per status", "SELECT status, COUNT(*) AS n FROM tasks GROUP BY status ORDER BY status")

# Many-to-many: who is in the project?
show("project members", """
    SELECT p.name AS project, u.display_name AS member
    FROM project_members pm
    JOIN projects p ON p.id = pm.project_id
    JOIN users u ON u.id = pm.user_id
""")

# Constraints: the database refuses bad data, even if our Python code has a bug.
bad = {
    "duplicate email":   "INSERT INTO users (email, display_name, password_hash) VALUES ('aisha@uni.ac.kr', 'X', 'h')",
    "invalid status":    "INSERT INTO tasks (project_id, title, status) VALUES (1, 'x', 'finished')",
    "task in no project": "INSERT INTO tasks (project_id, title) VALUES (999, 'orphan')",
    "missing title":     "INSERT INTO tasks (project_id, title) VALUES (1, NULL)",
}
print()
for label, sql in bad.items():
    try:
        con.execute(sql)
        print("UNEXPECTEDLY ACCEPTED:", label)
    except sqlite3.IntegrityError as e:
        print(f"rejected [{label}]: {e}")
```
*(File: `code/topic-01/part2_schema.py`)*

**What to notice:**
- `PRAGMA foreign_keys = ON`: SQLite does **not** enforce foreign keys unless you turn this on for each connection. (PostgreSQL always enforces them.) An AI-generated script that omits this "works" while silently allowing orphans.
- `with con:` is a *transaction block* (Concept 9). All the inserts commit together.
- `password_hash`: we never store real passwords. That is Topic 03; here it is a placeholder.
- The four `bad` inserts are *rejected by the database*. This is exactly what you want.

---

### PART 3 · Day 3 · Safe, fast, real: transactions, indexes, injection, Python integration
*New concepts: 4 (transactions, indexes, SQL injection, data-access layer)*

#### Concept 9 — Transactions: all or nothing **[ESSENTIAL]**

**The problem.** Creating a project needs two steps: insert the project, then add the owner as a member. If the server crashes between the steps, you have a project nobody belongs to.

**Mental model.** A **transaction** wraps steps into one unit: either *all* succeed (`COMMIT`) or *none* do (`ROLLBACK`). Think of a bank transfer: the debit and the credit must both happen.

**Terms.** *Commit*: make permanent. *Rollback*: undo everything since the transaction began. In Python's `sqlite3`, `with con:` commits if the block finishes and rolls back if an exception escapes it.

#### Concept 10 — Indexes (conceptually) **[ESSENTIAL idea · USEFUL details]**

**The problem.** `WHERE title = 'task 77777'` on a table of 100,000 rows: the database reads **every row** (a *full table scan*). With millions of rows, pages become slow.

**Mental model.** An index is the **index at the back of a textbook**: a sorted list of values with pointers to where they live. The database jumps straight to the answer.

**Trade-offs (the key judgement skill).** Indexes make reads faster but writes slower and use space. So: don't index everything. Index columns you frequently *search or join on* (foreign keys like `tasks.project_id` are usual candidates), and **measure** with `EXPLAIN QUERY PLAN` (SQLite) / `EXPLAIN` (PostgreSQL) instead of guessing. Primary keys and `UNIQUE` columns are indexed automatically.

#### Concept 11 — SQL injection and parameterized queries **[ESSENTIAL]**

**The problem.** If you build SQL by gluing user text into a string, the user can write SQL. Typing `' OR '1'='1` as an email turns "find this user" into "find everybody". Real attackers use this to read or destroy entire databases.

**Mental model.** Keep **code** and **data** separate. The SQL text is fixed; values go through `?` placeholders and can never be interpreted as SQL.

**Rule (memorize):** *Never* put user input into SQL with f-strings, `+`, `%`, or `.format()`. Placeholders protect **values**; for dynamic column/table names, choose from a fixed allowlist in your code.

#### Concept 12 — The data-access layer: using a database inside an application **[ESSENTIAL]**

**The problem.** SQL strings scattered across 40 files are impossible to review, test, or secure.

**Mental model.** Put database code in *one module* of small functions (`create_user`, `create_project`, `find_user_by_email`). The rest of the app (the API, the UI) calls those functions and never writes SQL. Then changing or auditing the database code means reading one place, and an AI agent can be told "only edit `db.py`".

```mermaid
flowchart LR
    UI["Frontend<br/>(browser/app)"] -->|HTTP request| API["API / server code<br/>(Topic 06)"]
    API -->|"calls functions"| DAL["Data-access layer<br/>db.py: create_user, create_project..."]
    DAL -->|"SQL with ? placeholders"| DB[("Database<br/>StudyHub.db")]
```

**Registration, step by step.** A user submits the sign-up form → the API validates input → `create_user()` runs `INSERT ... VALUES (?, ?)` → the `UNIQUE` constraint rejects a duplicate email → the function turns that error into "email already registered" → on success the new row's `id` is returned. Login later uses `find_user_by_email()`.

> **🛑 STOP 3.** (a) Explain, to a friend who never studied databases, why the half-created project problem happens without a transaction. (b) Name one column in StudyHub you'd index and one you wouldn't, and justify both. (c) Why do placeholders stop injection even if the attacker types perfect SQL?

#### Part 3 — Implementation

```python
# part3_app.py: transactions, an index, safe queries, and a tiny data-access layer
import sqlite3

def connect(path=":memory:"):
    con = sqlite3.connect(path)
    con.execute("PRAGMA foreign_keys = ON")
    con.row_factory = sqlite3.Row
    return con

def init_schema(con):
    con.executescript("""
        CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL);
        CREATE TABLE projects (id INTEGER PRIMARY KEY, name TEXT NOT NULL,
                               owner_id INTEGER NOT NULL REFERENCES users(id));
        CREATE TABLE project_members (
            project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            user_id    INTEGER NOT NULL REFERENCES users(id),
            PRIMARY KEY (project_id, user_id));
        CREATE TABLE tasks (id INTEGER PRIMARY KEY, project_id INTEGER NOT NULL REFERENCES projects(id),
                            title TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'todo',
                            assignee_id INTEGER REFERENCES users(id));
    """)

# ---- A tiny data-access layer: the ONLY place in the app that writes SQL ----
def create_user(con, email, display_name):
    with con:
        return con.execute("INSERT INTO users (email, display_name) VALUES (?, ?)",
                           (email, display_name)).lastrowid

def create_project(con, owner_id, name, _crash_for_demo=False):
    """Creates the project AND adds the owner as a member: both steps or neither."""
    with con:  # BEGIN ... COMMIT, or ROLLBACK if an exception escapes this block
        project_id = con.execute("INSERT INTO projects (name, owner_id) VALUES (?, ?)",
                                 (name, owner_id)).lastrowid
        if _crash_for_demo:
            raise RuntimeError("simulated crash between the two steps")
        con.execute("INSERT INTO project_members (project_id, user_id) VALUES (?, ?)",
                    (project_id, owner_id))
        return project_id

def find_user_by_email(con, email):
    # Safe: the value is passed separately from the SQL text
    return con.execute("SELECT id, display_name FROM users WHERE email = ?", (email,)).fetchone()

def find_user_by_email_UNSAFE(con, email):
    # DANGEROUS: user input is glued into the SQL text (SQL injection)
    return con.execute(f"SELECT id, display_name FROM users WHERE email = '{email}'").fetchall()

if __name__ == "__main__":
    con = connect()
    init_schema(con)
    uid = create_user(con, "aisha@uni.ac.kr", "Aisha")
    create_user(con, "bruno@uni.ac.kr", "Bruno")

    # --- Transactions ---
    try:
        create_project(con, uid, "Half-made project", _crash_for_demo=True)
    except RuntimeError as e:
        print("crash:", e)
    print("projects after crash:", con.execute("SELECT COUNT(*) FROM projects").fetchone()[0], "(rolled back)")
    pid = create_project(con, uid, "Capstone Team")
    print("members of project", pid, ":", con.execute(
        "SELECT COUNT(*) FROM project_members WHERE project_id = ?", (pid,)).fetchone()[0])

    # --- SQL injection ---
    attack = "' OR '1'='1"
    print("unsafe returns:", len(find_user_by_email_UNSAFE(con, attack)), "users (should be 0!)")
    print("safe returns:  ", find_user_by_email(con, attack))

    # --- Indexes (concept demo) ---
    with con:
        con.executemany("INSERT INTO tasks (project_id, title, assignee_id) VALUES (?, ?, ?)",
                        [(pid, f"task {i}", 1 + i % 2) for i in range(100_000)])
    q = "SELECT COUNT(*) FROM tasks WHERE title = 'task 77777'"
    print("before index:", [r["detail"] for r in con.execute("EXPLAIN QUERY PLAN " + q)])
    con.execute("CREATE INDEX idx_tasks_title ON tasks(title)")
    print("after index: ", [r["detail"] for r in con.execute("EXPLAIN QUERY PLAN " + q)])
```
*(File: `code/topic-01/part3_app.py`)*

**What to notice:**
- `create_project` has two inserts inside one `with con:`. The simulated crash proves the first insert is undone ("projects after crash: 0").
- `find_user_by_email_UNSAFE` returns users for an attack string; the safe version returns nothing. The only difference is `?` versus an f-string.
- The query plan changes from `SCAN tasks` (reads everything) to `SEARCH ... USING ... INDEX` (jumps to the answer).

---

## D. Real-world application examples

| Feature in a real app | Database concepts behind it |
|---|---|
| Sign-up / login | `users` table, `UNIQUE` email, parameterized lookup |
| "My projects" page | `JOIN` through `project_members` |
| Marking a task done | `UPDATE ... WHERE id = ?` |
| "Overdue tasks" badge | `WHERE due_date < ? AND status <> 'done'` + index on `due_date` |
| Creating a project with its owner | Transaction |
| Team dashboard "tasks per person" | `GROUP BY assignee_id` + `COUNT` |

The same ideas power e-commerce orders, hospital records, booking systems, and every FDE project you will meet: customers describe their business as *things and relationships between them*, and your first job is to turn that into tables.

## E. Technical architecture

Where the database sits in the StudyHub you will keep building:

```mermaid
flowchart TB
    subgraph Client
      B["Browser / mobile app"]
    end
    subgraph Server["Server (grows over the month)"]
      A["API layer<br/>routes, validation (Topic 06)"]
      S["Security layer<br/>login, permissions (Topics 03, 05)"]
      D["Data-access layer (this topic)"]
    end
    DB[("Database<br/>tables + constraints + indexes")]
    B --> A --> S --> D --> DB
```

Key idea: **the database is private.** Browsers never talk to it directly; only your server code does.

## F. Practical implementation

The three scripts above *are* the implementation. Run them with `python part1_crud.py`, etc. Then **change them**: add a column, break a constraint on purpose, remove `WHERE` from an `UPDATE` on a copy, delete the `PRAGMA` line and watch the orphan insert succeed. Breaking things deliberately is the fastest route to understanding.

## G. How to use LLMs and AI coding assistants for this task

**Engineering thinking first, then AI.** Before prompting, decide: what are the *things* (tables), their *relationships*, and the *rules* (constraints)? Write these in 5–10 lines. If you cannot, the AI will invent them for you, and you will not notice the mistakes.

**A good engineering prompt** gives: context, the task, the existing schema, hard constraints, and the output you want.

```text
Context: StudyHub, a university task manager. Python 3.12, standard-library sqlite3 only, no ORM.
Task: write create_user(con, email, display_name, password_hash) in db.py.
Existing schema: <paste the CREATE TABLE statements>
Requirements:
- Use parameterized queries only (no f-strings in SQL).
- Do not change the schema or add dependencies.
- If the email already exists, raise EmailAlreadyExists (define this exception).
- Return the new user's id. Commit on success, roll back on failure.
Output: the function, 3 pytest tests (success, duplicate email, rollback), and a list of any assumptions you made.
```

**How to review what comes back (your checklist).**
1. Is every SQL value passed through `?`, with no f-string or `+` building SQL?
2. Does it match **my** schema (table and column names), or did it invent some? (Invented names and methods are called *hallucinations*.)
3. Are related writes inside one transaction? Is `commit` present?
4. Does it enable foreign keys (`PRAGMA foreign_keys = ON`)?
5. Are errors handled (duplicate email, missing row) instead of crashing or silently passing?
6. Are passwords or secrets stored or logged in plain text?
7. Does it do more than I asked (extra tables, dropped data)? Reject unrequested changes.
8. **Run it, then run tests that try to break it.** Never trust code you haven't executed.

**Spot-the-bug (your exercise).** An AI assistant produced this "registration" function. Find at least **five** serious problems *before* reading on, and send me your list.

```python
import sqlite3

def register(email, password):
    conn = sqlite3.connect("app.db")
    cur = conn.cursor()
    cur.execute(f"INSERT INTO users VALUES (NULL, '{email}', '{password}')")
    return cur.lastrowid
```

**Keeping AI agents safe around databases.** Point agents at a **copy** of the data (never production); forbid `DROP`, `DELETE` without `WHERE`, and schema changes unless you ask; ask for a *plan* before edits; keep the database code in one module so the blast radius is small; commit to Git before every AI session so you can undo.

## H. Common mistakes and how to fix them

| Mistake | What happens | Fix |
|---|---|---|
| `UPDATE`/`DELETE` without `WHERE` | Every row changes or disappears | Write `WHERE` first; test with `SELECT` using the same `WHERE` |
| Forgetting `commit()` | Data vanishes when the program ends | Use `with con:` |
| SQL built with f-strings | SQL injection | Use `?` placeholders |
| Not enabling `PRAGMA foreign_keys` (SQLite) | Orphan rows accepted silently | Enable on every connection |
| Copying data instead of linking | Inconsistent, hard to update | Foreign key to one source of truth |
| `= NULL` instead of `IS NULL` | Query returns nothing | Use `IS NULL` |
| Storing plaintext passwords | One leak exposes every user | Store only hashes (Topic 03) |
| Checking uniqueness only in Python | Duplicates under concurrent requests | `UNIQUE` constraint + catch the error |
| Indexing every column "for speed" | Slower writes, wasted space | Index what you search/join on; measure |
| Trusting AI output without running it | Hallucinated tables, hidden bugs | Review checklist (Section G) + tests |

## I. Practical exercises (do these yourself; no solutions provided)

**Part 1 (Day 1)**
1. Create a `notes` table (`id`, `title` required, `body`, `created_at`). Insert 5 notes. Write queries for: all notes newest first; notes whose title contains "exam" (hint: `LIKE '%exam%'`); the 3 most recent.
2. Update one note's title, then delete another. After each, run a `SELECT` to **prove** the change, and print `rowcount`.
3. On a *copy* of your data, run an `UPDATE` without `WHERE`. Describe in one sentence what it did and how you'd have prevented it.

**Part 2 (Day 2)**
4. Build the StudyHub schema from scratch **without looking at my file** (users, projects, project_members, tasks) and prove four constraints reject bad data.
5. Write three queries: (a) all tasks for project 1 with the assignee's name; (b) members of a project; (c) number of tasks per user (include users with zero tasks: that needs a `LEFT JOIN`).
6. Add a `comments` table (comment on a task, written by a user). Draw it in the ER diagram. Which side holds each foreign key and why?

**Part 3 (Day 3)**
7. Write `add_member(con, project_id, user_id)` in your own `db.py` that handles "already a member" gracefully.
8. Write a test (plain `assert` is fine) proving a failed multi-step operation leaves **no** partial data.
9. Make a table of 200,000 rows, time a lookup before and after adding an index, and record both `EXPLAIN QUERY PLAN` outputs.

## J. A small real-world engineering task

**Customer request (from a "club leader"):** *"I want to see which tasks are due in the next 7 days, who they're assigned to, and let people comment on tasks."*

Deliver, in a GitHub repo folder `studyhub-db/`:
1. `schema.sql` including the `comments` table with sensible constraints and one index you can justify.
2. `db.py` containing: `create_user`, `create_project` (transactional), `add_comment`, `tasks_due_soon(con, project_id, days)`.
3. `test_db.py` with at least 6 tests (including a rollback test and an injection attempt).
4. `README.md` (10–15 lines): the tables, the relationships, and *two design decisions you made and why*.

**Process:** write your requirements list first → draft schema yourself → *then* use an AI assistant (Section G prompt) for `db.py` and tests → review with the checklist → fix what is wrong → send me the result and I will `EVALUATE` it on correctness, readability, security and engineering quality.

## K. Knowledge check (reasoning, not memorization)

Reply with your answers. I will challenge any answer that is vague or wrong; no answer key is given here on purpose.

1. A teammate says, "I'll store the project's name on every task row; it's simpler." Give two concrete things that will go wrong and the design that avoids them.
2. Why must `UNIQUE(email)` live in the database even if the Python code already checks for duplicates?
3. When would you choose `LEFT JOIN` over `JOIN`? Give a StudyHub example.
4. What would happen in StudyHub if `PRAGMA foreign_keys` were off and a project were deleted? How could you notice?
5. Explain in plain words what a transaction guarantees, using an example that is not a bank transfer.
6. Someone says "I added an index on every column, so we're done optimizing." What is wrong with that statement?
7. Why do placeholders defeat SQL injection when escaping quotes by hand often fails?
8. An AI agent proposes `DELETE FROM tasks WHERE status = 'done'` to "clean up". List three questions you ask or checks you do before allowing it.

## Optional — ADVANCED awareness (read last; not required this month)

Know that these exist and what they are *for*. Do **not** try to master them now.
- **Isolation levels and anomalies:** rules for what concurrent transactions can see of each other; relevant when many users edit the same data at once.
- **MVCC:** keeping multiple versions of a row so readers don't block writers.
- **WAL (write-ahead log):** how a database survives a crash without losing committed data.
- **Query planner:** the part of the database that chooses *how* to run your SQL (e.g., whether to use an index).
- **Normal forms (1NF–3NF), replication, sharding:** formal design rules and scaling techniques.

When you are ready: `DEEP DIVE [concept]`, or read `Optional-Deep-Dives/01-Database-Engineering-ADVANCED.md`.

## L. Recommended learning resources

> **Verification note.** I opened/confirmed the SQLBolt lesson-1 page and the Python `sqlite3` documentation page through search while preparing this. The other links are standard, long-lived pages that I know, but I could not open them from here; if one fails, tell me and I'll replace it. All items below are **free** unless stated.

| # | Resource | Study exactly | Why | Time |
|---|---|---|---|---|
| 1 | SQLBolt — https://sqlbolt.com/lesson/select_queries_introduction (lesson list at https://sqlbolt.com) | **Day 1:** Lessons 1–4 (SELECT, constraints, filtering/sorting) plus 13–15 (INSERT, UPDATE, DELETE) and 16 (CREATE TABLE). **Day 2:** Lessons 6–8 (JOINs, outer JOINs, NULLs) and 10–11 (aggregates). | Interactive, in-browser, instant feedback; exactly the SQL you need | ~3 h Day 1, ~1.5 h Day 2 |
| 2 | Python `sqlite3` docs — https://docs.python.org/3.12/library/sqlite3.html | The **Tutorial** section (create, insert, query) and the **How-to guides** on *placeholders* and the *connection context manager* | The official source for everything in `part1`–`part3` | ~1 h |
| 3 | PostgreSQL tutorial — https://www.postgresql.org/docs/current/tutorial-fk.html and https://www.postgresql.org/docs/current/tutorial-transactions.html | Only these two short pages (Foreign Keys; Transactions) | Clear official explanations; same ideas as SQLite | ~20 min |
| 4 | *Use The Index, Luke* — https://use-the-index-luke.com/sql/anatomy | Only "Anatomy of an SQL Index" (first chapter) | The best explanation of what an index is; **stop after this chapter, the rest is too advanced for now** | ~30 min |
| 5 | freeCodeCamp, "A Beginner's Guide to SQL" — https://www.freecodecamp.org/news/a-beginners-guide-to-sql/ | Optional: skim if SQLBolt feels fast; it also links a video walkthrough | Second explanation in different words | ~1 h, optional |
| 6 | DB Browser for SQLite — https://sqlitebrowser.org/ | Open `studyhub.db` files and look at your tables | Seeing the data makes concepts concrete | ~15 min setup |

**Too advanced for now (skip):** database-internals courses/papers, PostgreSQL concurrency chapters, ORMs (SQLAlchemy is a later, optional step).

## M. Summary and completion checklist

**What you learned.** A database is the application's durable, rule-enforcing memory. You model *things* as tables, link them with foreign keys, enforce rules with constraints, combine data with joins, protect multi-step changes with transactions, speed up searches with indexes, and talk to it from Python through parameterized queries inside one data-access module.

**What to remember.**
1. Rules belong in the database (constraints), not only in code.
2. Store each fact once; link with keys.
3. `WHERE` on every update and delete.
4. Never build SQL from user input.
5. Multi-step change ⇒ transaction.
6. Index what you search by, and measure.
7. Never trust AI-written database code you haven't read, run, and tested.

**What you can now implement.** The data layer for a small application: schema, CRUD, relationships, safe queries, atomic operations.

**What to practice further.** Joins with three tables, `GROUP BY` summaries, writing tests for database functions, and reading `EXPLAIN` output.

**Completion checklist (all must be true before this topic is marked complete).**
- [ ] I completed all Part 1–3 exercises myself (I may ask for `HINT`).
- [ ] I answered K1–K8 and fixed the gaps you pointed out.
- [ ] I found ≥ 5 problems in the spot-the-bug code and can explain the consequence of each.
- [ ] My Section J repo exists with schema, `db.py`, ≥ 6 passing tests and a README.
- [ ] I can explain, without notes, why placeholders prevent injection and what a transaction guarantees.
- [ ] I can sketch the StudyHub ER diagram from memory.

**Next:** tell me when you start (`START` / `CONTINUE`). I will walk through Part 1 with you and wait for your answers to **STOP 1**. I will *not* advance to Topic 02 until you have shown me the work above and say `NEXT TOPIC`.
