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
