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
