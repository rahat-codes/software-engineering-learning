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
