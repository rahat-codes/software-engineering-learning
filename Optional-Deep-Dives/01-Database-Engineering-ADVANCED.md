> ⚠️ **OPTIONAL / ADVANCED REFERENCE — NOT part of your 30-day path.**
> This is the original, dense version of Topic 01 (replaced by the new lesson in `Phase-1-Foundations/01-Database-Engineering.md`).
> Do **not** study it now. Open it only when you use `DEEP DIVE` or after the capstone (isolation levels, MVCC, WAL, query planner, PostgreSQL concurrency, advanced projects).

# Topic 01 — Database Engineering

> **Phase 1 — Engineering Foundations** · Topic 1 of 13
> **Prerequisites:** basic Python, comfort with a terminal. No prior SQL required.
> **Primary stack:** SQL, **SQLite** (zero install, ships with Python) for hands-on work, **PostgreSQL** for production-grade concepts.
> **Estimated study time:** 25–40 hours including exercises and the project.

**How to read this document.** Code blocks marked `# example-N` are complete and were executed before delivery. Blocks labelled *Conceptual* illustrate an idea and are not production-ready. PostgreSQL-specific behaviour is flagged; SQLite differs in several places and I say where.

## Table of Contents

- [A. Learning Objectives](#a-learning-objectives)
- [B. Fundamentals](#b-fundamentals)
- [C. Technical Architecture](#c-technical-architecture)
- [D. Practical Coding](#d-practical-coding)
- [E. Tools and Technologies](#e-tools-and-technologies)
- [F. Real-World Engineering Scenarios](#f-real-world-engineering-scenarios)
- [G. Security and Best Practices](#g-security-and-best-practices)
- [H. Hands-On Exercises](#h-hands-on-exercises)
- [I. Practical Project](#i-practical-project)
- [J. Interview Preparation](#j-interview-preparation)
- [K. Knowledge Assessment](#k-knowledge-assessment)
- [L. Learning Resources](#l-learning-resources)
- [M. Completion Checklist](#m-completion-checklist)

---

## A. Learning Objectives

### What you will learn

1. How data is modelled (relational model, keys, constraints, normalization) and why that matters more than any tool.
2. SQL as a language for *declaring* what data you want, from basics through joins, aggregation, CTEs, and window functions.
3. How a database stores data and finds it quickly: pages, indexes, B-trees, query planners.
4. How databases stay correct under failure and concurrency: transactions, ACID, isolation levels, MVCC, locks, deadlocks.
5. How applications talk to databases safely: parameterized queries, connection pooling, ORMs, migrations.
6. When *not* to use a relational database, and what the alternatives trade away.

### Why this topic matters

Nearly every production system is a thin layer of logic on top of durable state. Bugs in state handling (lost updates, double charges, corrupted records, slow queries) are the most expensive bugs, because they are persistent and often silent. Every later topic in this curriculum depends on this one: authentication stores credentials in a database, system design is largely about where state lives, scalability usually means scaling the database first, and disaster recovery is about restoring it.

### How professional engineers use it

- Design schemas *before* writing application code, and review them like APIs, because they are far harder to change later.
- Read query plans (`EXPLAIN`) as routinely as stack traces.
- Treat every schema change as a deployable, reversible, version-controlled **migration**.
- Choose isolation levels and constraints deliberately; let the database enforce invariants so application bugs cannot violate them.
- Keep the database private, least-privileged, backed up, and monitored.

### After completing this topic you should be able to

- Design a normalized schema for a new domain and justify every key, constraint and index.
- Write non-trivial SQL (multi-table joins, aggregation, CTEs, window functions) without an AI assistant.
- Read a query plan and explain why a query is slow and how to fix it.
- Explain, with examples, what each ACID property guarantees and which anomalies each isolation level permits.
- Implement concurrency-safe operations (transfers, inventory, bookings) using transactions, constraints and locking.
- Write a safe data-access layer in Python and a versioned migration.
- Decide between SQL and NoSQL for a given workload and defend the decision.

---

## B. Fundamentals

### B.1 Data, Databases, and the DBMS

**Definition.** A **database** is an organized collection of data. A **DBMS** (Database Management System) is the software that stores it, enforces rules on it, and lets many clients read and write it safely. PostgreSQL, MySQL, SQLite, and Oracle are *relational* DBMSs (RDBMS).

**Why it exists.** You could store data in files (JSON, CSV). That works until you need: (1) fast lookups in millions of rows, (2) several programs writing at once without corrupting each other, (3) surviving a crash mid-write, (4) enforcing rules ("an order must belong to a real customer"), (5) querying by relationships. Re-implementing these correctly is a multi-decade research problem; a DBMS is the packaged solution.

**How it works internally (overview).** A DBMS is layered: a *client protocol* receives SQL → a *parser/planner/optimizer* decides how to execute it → an *executor* runs the plan → a *storage engine* manages pages on disk, a memory cache (buffer pool), a transaction log (WAL), and locks/versions for concurrency. Section C unpacks every layer.

**Real-world example.** A bank's ledger. Thousands of simultaneous transfers; none may be lost or half-applied, even if the server loses power mid-transfer.

**Common misconceptions.**
- *"A database is just a place to save data."* It is also a concurrency-control and integrity-enforcement engine. If you only use it as a file, you waste its most valuable features.
- *"SQL is old, so it's obsolete."* Relational databases remain the default for most business systems because their guarantees are hard to replicate.
- *"The ORM means I don't need to know SQL."* ORMs generate SQL; you must read it to debug performance and correctness.

**When engineers use it.** Any time data must outlive a process, be shared between processes, or be queried flexibly.

### B.2 The Relational Model

**Definition.** Data is organized into **relations** (tables). A table has **columns** (attributes with a type) and **rows** (tuples; each one record). Relationships between tables are expressed with *values* (keys), not pointers.

**Why it exists.** Before the relational model (E. F. Codd, 1970), data was stored in hierarchical or network structures where applications navigated physical pointers. Changing storage layout broke programs. Codd's insight: describe data logically and let the system decide how to retrieve it (*data independence*). That idea is why you can add an index later without changing a single query.

**How it works internally.** Logically, a table is a *set* of rows (no inherent order). Physically, rows are stored in pages (typically 8 KB in PostgreSQL; 4 KB default in SQLite) in some storage order. **Without `ORDER BY`, result order is unspecified**, even if it "looks sorted" today.

**Real-world example.**

| `customers` | | |
|---|---|---|
| **id** | name | email |
| 1 | Aisha | aisha@example.com |
| 2 | Bruno | bruno@example.com |

| `orders` | | |
|---|---|---|
| **id** | customer_id → customers.id | total_cents |
| 10 | 1 | 4999 |
| 11 | 1 | 1250 |

Order 10 "belongs to" customer 1 purely through the stored value `1`.

**Misconceptions.** "Relational" does *not* mean "has relationships between tables." A *relation* is the mathematical term for the table itself.

**When used.** Whenever data has well-defined structure and relationships, and correctness matters more than schema flexibility.

### B.3 Keys and Constraints

Constraints are **rules the database enforces**, so no buggy application can violate them. This is the most underused feature among beginners.

| Constraint | Meaning | Why it exists |
|---|---|---|
| `PRIMARY KEY` | Uniquely identifies a row; implies `UNIQUE` + `NOT NULL` | Every row must be addressable |
| `FOREIGN KEY` | Value must exist in another table's key | Prevents "orphans" (orders for deleted customers) |
| `UNIQUE` | No two rows share this value (or combination) | Business uniqueness, e.g. email |
| `NOT NULL` | Column must have a value | `NULL` is "unknown," a frequent source of bugs |
| `CHECK` | Arbitrary boolean rule per row, e.g. `price_cents >= 0` | Domain rules |
| `DEFAULT` | Value used when none given | Safe defaults |

**Natural vs. surrogate keys.** A *natural key* comes from the real world (email, ISBN); a *surrogate key* is generated (auto-increment integer, UUID). Natural keys change (people change email) and changing a primary key cascades through every referencing row, so most engineers use surrogate primary keys and put `UNIQUE` on natural identifiers.

**Integer vs. UUID keys.** Sequential integers are compact and index-friendly but guessable (a security concern if exposed in URLs: `/users/1042`) and awkward across multiple writers. Random UUIDv4 values are globally unique but larger and scatter inserts across the index, hurting locality. Time-ordered UUIDs (UUIDv7) aim at both. Trade-off, not a winner.

**Referential actions.** `ON DELETE RESTRICT/NO ACTION` (refuse), `CASCADE` (delete children), `SET NULL`. Use `CASCADE` sparingly; an accidental delete can wipe a lot.

**Misconception.** "Constraints slow things down, so enforce rules in code." Code-only checks are racy (two requests can both pass the check, then both insert). Only the database can enforce uniqueness atomically.

**`NULL` deserves its own warning.** `NULL` means *unknown*, not zero or empty. `NULL = NULL` is not true (it is `NULL`); use `IS NULL`. `WHERE x <> 5` excludes rows where `x` is `NULL`. Aggregates like `COUNT(col)` skip `NULL`; `COUNT(*)` counts rows.

### B.4 Data Types (the choices that bite later)

| Data | Use | Avoid | Why |
|---|---|---|---|
| Money | Integer minor units (`cents`) or `NUMERIC(p,s)` | `FLOAT`/`REAL` | Binary floating point cannot represent 0.1 exactly: `0.1 + 0.2 ≠ 0.3` |
| Timestamps | UTC, timezone-aware (`TIMESTAMPTZ` in PostgreSQL) | Local time without zone | Daylight saving and travel create ambiguous or missing times |
| Identifiers | Integer or UUID | Names, emails | Mutable |
| Booleans/enums | `BOOLEAN`, `CHECK (col IN (...))`, or lookup table | Free text | Typos become data |
| Text | `TEXT`/`VARCHAR` | Comma-separated lists in one column | Violates 1NF; cannot be constrained or indexed well |

SQLite caveat: SQLite uses *dynamic typing* ("type affinity"): by default a column declared `INTEGER` can still store text that cannot convert. Declare tables with `STRICT` (SQLite ≥ 3.37) to enforce types. PostgreSQL is strictly typed.

### B.5 Normalization

**Definition.** Normalization is organizing tables so each fact is stored **once**, in the place it belongs.

**Why it exists.** Redundant data causes **anomalies**:
- *Update anomaly:* a customer's address is stored on every order; you update 9 of 10 rows and now the data contradicts itself.
- *Insert anomaly:* you cannot record a new product until someone orders it.
- *Delete anomaly:* deleting the last order for a customer deletes the only record of the customer.

**How it works: the normal forms (practical view).**

- **1NF:** each cell holds one atomic value; no repeating groups (`phone1, phone2, phone3`) and no lists inside a cell.
- **2NF:** (applies to composite keys) every non-key column depends on the *whole* key, not part of it.
- **3NF:** non-key columns depend *only* on the key, not on other non-key columns. Rule of thumb: *"every non-key attribute depends on the key, the whole key, and nothing but the key."*
- **BCNF:** a stricter 3NF where every determinant is a candidate key. In practice 3NF/BCNF are the target for transactional (OLTP) systems.

**Worked example (one table → normalized).**

```text
orders_bad(order_id, customer_name, customer_email, product_name, product_price, qty)
```
Problems: customer data repeats per order line (update anomaly); `product_price` depends on `product_name`, not on the order (3NF violation). Normalized:

```text
customers(id PK, name, email UNIQUE)
products(id PK, name, price_cents)
orders(id PK, customer_id FK, created_at)
order_items(order_id FK, product_id FK, qty, unit_price_cents, PRIMARY KEY(order_id, product_id))
```
Note `unit_price_cents` *is* stored on `order_items` deliberately: it records the price **at the time of purchase**, which is a different fact from the product's current price. Recognizing when two similar-looking columns are genuinely different facts is the skill.

**Denormalization** is the deliberate, measured reintroduction of redundancy for read performance (e.g., a cached `order_total_cents`). Do it only after you have measured a problem, and keep the redundant copy consistent (via transaction, trigger, or periodic recompute).

**Misconceptions.** "More normalization is always better." Over-normalizing creates join-heavy queries. "Denormalize for speed from day one" is the opposite mistake.

### B.6 Relationships and Entity-Relationship Modelling

- **One-to-many (1:N):** foreign key on the "many" side (`orders.customer_id`).
- **Many-to-many (N:M):** needs a **junction table** (`order_items`, `student_courses`). The junction table often carries its own data (quantity, grade, enrolled_at).
- **One-to-one (1:1):** foreign key that is also `UNIQUE`; used to split rarely-used or sensitive columns.

### B.7 SQL: the language

SQL is *declarative*: you describe the result; the planner chooses the algorithm. It has sub-languages: **DDL** (`CREATE`, `ALTER`, `DROP`), **DML** (`SELECT`, `INSERT`, `UPDATE`, `DELETE`), **DCL** (`GRANT`, `REVOKE`), **TCL** (`BEGIN`, `COMMIT`, `ROLLBACK`).

**Logical order of evaluation** (not the order you type it): `FROM/JOIN` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `DISTINCT` → `ORDER BY` → `LIMIT`. This explains why you cannot use a `SELECT` alias in `WHERE` but you can in `ORDER BY`.

**Joins.**

| Join | Returns |
|---|---|
| `INNER JOIN` | Only rows with a match on both sides |
| `LEFT JOIN` | All left rows; right columns `NULL` when no match |
| `RIGHT JOIN` | Mirror of left (rarely needed; swap table order) |
| `FULL OUTER JOIN` | All rows from both (PostgreSQL yes; SQLite ≥ 3.39) |
| `CROSS JOIN` | Cartesian product (every combination) |

Common bug: filtering the *right* table of a `LEFT JOIN` in `WHERE` silently turns it into an inner join; put that condition in the `ON` clause instead.

**Aggregation.** `GROUP BY` collapses rows into groups; `WHERE` filters rows *before* grouping, `HAVING` filters groups *after*.

**Subqueries and CTEs.** A CTE (`WITH name AS (...)`) names an intermediate result, making complex queries readable. Recursive CTEs traverse hierarchies (org charts, category trees).

**Window functions.** Compute across related rows *without collapsing them*: `ROW_NUMBER()`, `RANK()`, `LAG()/LEAD()`, running totals with `SUM(x) OVER (PARTITION BY ... ORDER BY ...)`. Essential for "top N per group" and time-series analysis.

**Worked example (window function).**

```sql
-- Each customer's most recent order (top-1 per group)
SELECT customer_id, id AS order_id, created_at
FROM (
  SELECT o.*,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY created_at DESC) AS rn
  FROM orders o
) t
WHERE rn = 1;
```
`PARTITION BY` restarts numbering for each customer; `ORDER BY` inside `OVER` decides which row is #1.

**Set-based thinking.** Beginners write loops in Python that issue one query per row. Engineers write one query that processes the whole set. Databases are optimized for sets; per-row round trips are the root of the **N+1 problem** (Section D).

### B.8 How a Database Finds Data: Indexes

**Definition.** An **index** is a separate, sorted data structure that maps column values to row locations, like a book's index.

**Why it exists.** Without an index, finding `WHERE email = 'x'` requires a **sequential (full table) scan**: read every row, O(n). With a B-tree index it is O(log n), typically 3–4 page reads even for hundreds of millions of rows.

**How it works internally (B-tree).** Most indexes are **B-trees** (technically B+trees): a balanced, multi-way tree of disk pages. Each page holds many sorted keys (hundreds), so the tree is very shallow. Internal pages route the search; leaf pages hold keys plus row pointers and are linked left-to-right, which makes *range scans* (`BETWEEN`, `ORDER BY`) efficient. Inserts may split pages to keep the tree balanced.

**Index types you must know.**

| Type | Use |
|---|---|
| B-tree (default) | Equality, ranges, sorting, prefix `LIKE 'abc%'` (with right collation/ops) |
| Hash | Equality only (PostgreSQL has it; B-tree is usually enough) |
| GIN / GiST (PostgreSQL) | Full-text search, JSONB, arrays, geospatial |
| Unique index | Enforces uniqueness (what `UNIQUE` creates under the hood) |
| Composite (multi-column) | Queries filtering/sorting on several columns |
| Partial | Index only rows matching a condition (`WHERE status = 'pending'`) |
| Covering (`INCLUDE`, PostgreSQL) | Index holds extra columns so queries need no table lookup ("index-only scan") |

**Composite index rule: leftmost prefix.** An index on `(a, b, c)` helps queries filtering on `a`, or `a,b`, or `a,b,c`; it generally does **not** help a query filtering only on `b`. Column order matters: put equality-filtered columns first, then range/sort columns.

**The cost side.** Every index: (1) uses disk and memory, (2) must be updated on every `INSERT/UPDATE/DELETE`, slowing writes. Indexes are a *trade*: faster reads, slower writes, more storage.

**When the planner ignores your index (legitimately).**
- Table is tiny (scan is cheaper).
- Query returns a large fraction of rows (scanning sequentially is faster than random jumps).
- Function applied to the column: `WHERE lower(email) = ...` cannot use a plain index on `email` (create an expression index on `lower(email)`).
- Type mismatch or leading wildcard `LIKE '%abc'`.
- Stale statistics (run `ANALYZE`).

**Misconceptions.** "Index every column." No: it bloats storage and slows writes. "If it's slow, add an index." Diagnose first with `EXPLAIN`.

### B.9 Query Planning and `EXPLAIN`

**Definition.** The **query planner/optimizer** converts your declarative SQL into an **execution plan**: which index to use, join order, join algorithm. It estimates cost from **statistics** about data distribution.

**How to read a plan.** `EXPLAIN` shows the *planned* strategy; PostgreSQL's `EXPLAIN (ANALYZE, BUFFERS)` also *executes* the query and reports actual timings and row counts. Key things to look for:

| Plan node | Meaning | Red flag? |
|---|---|---|
| Seq Scan / `SCAN table` | Reads all rows | Yes on big tables with selective filters |
| Index Scan / `SEARCH ... USING INDEX` | Uses index to find rows | Usually good |
| Index Only Scan | Answers from index alone | Best case |
| Bitmap Heap Scan | Combines index hits then reads pages | Normal for medium selectivity |
| Nested Loop / Hash Join / Merge Join | Join algorithms | Nested loop on two big unindexed sets |
| Sort (external) | Sorting, possibly spilling to disk | If `Sort Method: external merge` |

Compare **estimated vs actual rows**. A large mismatch means bad statistics, the usual root cause of bad plans.

**Caution:** `EXPLAIN ANALYZE` on `INSERT/UPDATE/DELETE` really performs the change; wrap in a transaction and `ROLLBACK`.

### B.10 Transactions and ACID

**Definition.** A **transaction** groups several operations into one logical unit of work that either fully happens or doesn't happen at all.

**Why it exists.** Transfer $100 from A to B = two updates. If the server dies between them, $100 has vanished. Transactions make multi-step changes safe.

**ACID.**

| Property | Guarantee | Mechanism (conceptual) |
|---|---|---|
| **Atomicity** | All-or-nothing | Undo information / write-ahead log; rollback on failure |
| **Consistency** | Transactions move the DB from one *valid* state to another (constraints hold) | Constraints, triggers, plus correct application logic. Note: "C" is partly *your* responsibility |
| **Isolation** | Concurrent transactions don't see each other's partial work | Locks and/or MVCC |
| **Durability** | Once committed, data survives crashes | WAL flushed to disk (`fsync`) before commit returns |

**How durability works: the Write-Ahead Log (WAL).** Before modifying data pages, the DBMS appends a description of the change to a sequential log and flushes it to durable storage. On commit, only the log needs to be safely on disk (sequential writes are fast). After a crash, the DB *replays* the log to redo committed work and undo uncommitted work. Data pages can be written lazily later.

**Misconception.** "ACID means my app is correct." The "C" depends on constraints you define. A database cannot enforce a rule you never declared.

### B.11 Concurrency, Isolation Levels and Anomalies

Many sessions run simultaneously. **Isolation** defines what one transaction may observe of others' in-flight work. Stronger isolation = fewer weird results but more blocking/retries.

**Anomalies (the problems).**

| Anomaly | Description |
|---|---|
| **Dirty read** | Reading another transaction's *uncommitted* data |
| **Non-repeatable read** | Re-reading a row in the same transaction gives a different value (someone committed an update between) |
| **Phantom read** | Re-running a range query returns *new rows* (someone committed an insert) |
| **Lost update** | Two transactions read a value, both compute from it, both write; one overwrites the other |
| **Write skew** | Two transactions read overlapping data, each updates *different* rows based on what it read, jointly violating an invariant (e.g., two doctors both go off-call, leaving none) |

**Isolation levels (SQL standard names).**

| Level | Dirty read | Non-repeatable | Phantom | Notes |
|---|:--:|:--:|:--:|---|
| Read Uncommitted | possible | possible | possible | PostgreSQL treats it as Read Committed |
| **Read Committed** | no | possible | possible | **PostgreSQL default.** Each *statement* sees data committed before it began |
| Repeatable Read | no | no | standard allows; PostgreSQL's snapshot isolation prevents phantoms but allows **write skew** | PostgreSQL: whole transaction sees one snapshot; may raise serialization failure |
| **Serializable** | no | no | no | Outcome equals some serial order. PostgreSQL uses SSI; **you must retry** on serialization failures |

MySQL/InnoDB defaults to Repeatable Read. Behaviour differs between engines even for the same level name: always read your engine's documentation. SQLite is effectively serializable: it allows a single writer at a time.

**MVCC (Multi-Version Concurrency Control).** Instead of making readers wait for writers, the database keeps **multiple versions** of a row. A reader sees a consistent *snapshot*; writers create new versions. Result: *readers don't block writers and writers don't block readers*. Old versions are cleaned later (PostgreSQL's `VACUUM`). Trade-off: storage bloat and the need for vacuuming.

**Locking.** When two transactions want to write the same row, one waits. Useful tools:

- `SELECT ... FOR UPDATE`: lock rows you are about to modify (pessimistic locking). Others block until you commit.
- `SELECT ... FOR UPDATE SKIP LOCKED`: take whichever rows aren't locked; the standard building block for job queues in PostgreSQL.
- **Deadlock:** T1 locks row A then wants B; T2 locks B then wants A. The DB detects the cycle and aborts one transaction. Prevention: always lock resources in a **consistent order**; keep transactions short; retry on deadlock error.

**Optimistic vs pessimistic concurrency.**

| | Pessimistic | Optimistic |
|---|---|---|
| Idea | Lock first, then work | Work freely, check for conflict at write time |
| Mechanism | `SELECT ... FOR UPDATE` | A `version` column: `UPDATE ... WHERE id=? AND version=?`; zero rows updated = conflict |
| Best when | High contention, short critical sections | Low contention, long "think time" (user edits a form) |
| Cost | Blocking, deadlock risk | Retries on conflict |

**Misconception.** "A transaction makes my read-modify-write safe." Not automatically. Under Read Committed, `SELECT balance` then `UPDATE balance = <computed in Python>` can still lose updates. The safe forms are: single atomic statement (`UPDATE accounts SET balance = balance - 100 ...`), row locks, optimistic version checks, or Serializable with retries.

### B.12 Connections and Connection Pooling

**Definition.** A database **connection** is a session between a client and the server: authentication, session settings, and transaction state live on it.

**Why pooling exists.** Opening a connection is expensive (network handshake, TLS, authentication; in PostgreSQL each connection is a separate server process using real memory). Servers also cap connections (PostgreSQL's default `max_connections` is 100). A web app that opens one per request will exhaust the limit under load, or waste time reconnecting.

**How it works.** A **pool** keeps N open connections. Code *borrows* one, uses it, and *returns* it. If all are busy, requests wait (queue) up to a timeout. Libraries (SQLAlchemy's engine, psycopg_pool) do this in-process; external poolers (PgBouncer) sit between many app instances and the database.

**Rules of thumb.**
- Always return connections (context managers / `finally`). A leaked connection is a slow outage.
- Keep transactions short: a connection held "idle in transaction" blocks cleanup and locks rows.
- Pool size is *not* "as big as possible"; a few dozen well-used connections usually outperform hundreds. Size from the DB's cores and your workload, then measure (you'll do this properly in Topic 09, Load Testing).

### B.13 Schema Migrations

**Definition.** A **migration** is a versioned, ordered, repeatable script that changes the schema (and sometimes data) from one version to the next.

**Why it exists.** Code is deployed from version control; the database is a live, stateful system. Without migrations, "what does production's schema look like?" has no reliable answer and environments drift.

**How it works.** A tool stores a `schema_migrations` table of applied version IDs, then applies unapplied migrations in order, ideally each in a transaction. Tools: Alembic (Python/SQLAlchemy), Flyway, Liquibase, Django migrations, Prisma Migrate.

**Safe-change principles (the "expand/contract" pattern).**
1. *Expand:* add the new column/table (nullable or with default), deploy code that writes both.
2. *Backfill:* copy old data in small batches.
3. *Switch:* read from the new structure.
4. *Contract:* drop the old column in a later release.

Avoid in one step: renaming a column used by running code; adding `NOT NULL` without a default on a large table; creating a normal index on a busy PostgreSQL table (use `CREATE INDEX CONCURRENTLY`). Some operations take table-level locks that block all writes: know which before running them in production.

### B.14 ORMs and Query Builders

**Definition.** An **ORM** (Object-Relational Mapper) maps tables to classes and rows to objects (SQLAlchemy ORM, Django ORM). A **query builder** composes SQL programmatically without object mapping (SQLAlchemy Core).

**Why they exist.** Reduce boilerplate, provide parameterization by default, give portability and migrations integration.

**Costs (the "object-relational impedance mismatch").** Lazy loading hides queries (N+1), generated SQL can be inefficient, abstractions leak under complex queries. **Professional stance:** use the ORM for routine CRUD, drop to SQL for reports and hot paths, and always *look at the SQL it emits* (SQLAlchemy `echo=True`).

### B.15 Beyond Relational: NoSQL and Choosing a Store

"NoSQL" is a grab bag of different designs. Each relaxes something relational databases provide in exchange for something else.

| Family | Examples | Shape | Good at | Gives up |
|---|---|---|---|---|
| Key-value | Redis, DynamoDB | `key → value` | Caching, sessions, counters, extreme throughput | Ad-hoc queries, joins |
| Document | MongoDB, Firestore | JSON-like documents | Flexible/nested data read as a unit | Cross-document joins and (historically) multi-record transactions; you must design around access patterns |
| Wide-column | Cassandra, HBase | Partitioned rows, tunable consistency | Massive write throughput, multi-region | Flexible queries; requires query-first modelling |
| Graph | Neo4j | Nodes and edges | Deep relationship traversal | General-purpose workloads |
| Time-series | TimescaleDB, InfluxDB | Timestamped metrics | Ingest and downsample | General transactions |
| Vector | pgvector, Qdrant, Pinecone | Embeddings | Similarity search for AI | Exact relational semantics (pgvector adds this to PostgreSQL) |

**CAP and consistency models (careful version).** In a distributed system, when a *network partition* happens you must choose between **consistency** (reject/delay some requests to keep one correct view) and **availability** (keep answering, possibly with stale data). It is a statement about behaviour *during partitions*, not a "pick any two" menu for everyday operation. Many systems offer *eventual consistency*: replicas converge if updates stop.

**Default recommendation for most new products:** start with PostgreSQL. It handles relational data, JSON (`JSONB`), full-text search, and (with extensions) vectors and geospatial, so you often postpone adding a second datastore until measurements justify it. Add specialized stores (Redis for caching, a search engine, a vector DB) for a *demonstrated* need.

**OLTP vs OLAP.** *OLTP* = many small transactions (orders, logins); row-oriented, normalized. *OLAP* = few huge analytical queries (monthly revenue); often column-oriented warehouses (BigQuery, ClickHouse, DuckDB). Do not run heavy analytics on your primary OLTP database: replicate or export.

### B.16 Replication and Backups (brief; full treatment in Topics 08 and 12)

- **Replication:** copying changes from a *primary* to *replicas* for read scaling and failover. *Asynchronous* replication is fast but replicas lag (a user may not see their own write if reading from a replica: "read-your-writes" problem). *Synchronous* waits for acknowledgement, safer but slower.
- **Backups:** logical (`pg_dump`: SQL/data export) and physical (base backup + WAL archiving, enabling **point-in-time recovery**).
- **A backup you have never restored is not a backup.** Practise a restore.

---

## C. Technical Architecture

### C.1 Layers of a DBMS

```mermaid
flowchart TB
    Client["Client / Application<br/>(driver: psycopg, sqlite3)"] -->|"SQL over protocol"| Conn["Connection handling<br/>auth, sessions, pooling"]
    Conn --> Parser["Parser<br/>SQL text to syntax tree"]
    Parser --> Planner["Planner / Optimizer<br/>uses statistics, picks cheapest plan"]
    Planner --> Executor["Executor<br/>runs plan nodes: scans, joins, sorts"]
    Executor --> TxMgr["Transaction manager<br/>locks, MVCC snapshots"]
    Executor --> Buffer["Buffer pool (RAM cache of pages)"]
    Buffer <--> Disk[("Data files<br/>tables + indexes in pages")]
    TxMgr --> WAL[("Write-Ahead Log<br/>sequential, durable")]
    Buffer --> WAL
```

**Reading the diagram.** SQL text never touches data directly. It is parsed, then *planned* (this is where indexes are chosen), then executed against pages cached in RAM. Every change is logged to the WAL first.

### C.2 Life of a Query

```mermaid
sequenceDiagram
    participant App
    participant Pool as Connection Pool
    participant DB as Database Server
    participant Cache as Buffer Pool
    participant Disk
    App->>Pool: borrow connection
    Pool-->>App: connection
    App->>DB: SELECT ... WHERE email = $1  (parameters sent separately)
    DB->>DB: parse, plan (choose index scan)
    DB->>Cache: need index page + table page
    alt page in cache
        Cache-->>DB: page (fast, microseconds)
    else cache miss
        Cache->>Disk: read page (slow)
        Disk-->>Cache: page
        Cache-->>DB: page
    end
    DB-->>App: rows
    App->>Pool: return connection
```

### C.3 Durability: Write-Ahead Logging

```mermaid
sequenceDiagram
    participant T as Transaction
    participant B as Buffer Pool (RAM)
    participant W as WAL (disk, sequential)
    participant D as Data files (disk)
    T->>B: modify page (in memory only)
    T->>W: append change record
    T->>W: COMMIT: flush log to disk (fsync)
    W-->>T: commit acknowledged (durable)
    Note over B,D: dirty page written to data files LATER (checkpoint)
    Note over W,D: crash before that? On restart, replay WAL to redo committed changes
```

**Why this design?** Writing scattered data pages at commit time would be slow random I/O. Appending to a log is fast sequential I/O, and the log alone is enough to reconstruct the changes.

### C.4 B-tree Index Shape

```mermaid
flowchart TB
    R["Root page<br/>[ 100 | 200 ]"] --> I1["Internal<br/>[ 30 | 60 ]"]
    R --> I2["Internal<br/>[ 130 | 160 ]"]
    R --> I3["Internal<br/>[ 230 | 270 ]"]
    I1 --> L1["Leaf: 10 20 25<br/>to row pointers"]
    I1 --> L2["Leaf: 30 45 55"]
    I1 --> L3["Leaf: 60 80 95"]
    L1 -.next leaf.-> L2
    L2 -.next leaf.-> L3
```

A lookup walks root → internal → leaf (3 page reads here; real trees hold hundreds of keys per page so 1 billion rows need only ~4 levels). Dotted links between leaves are what make range scans fast.

### C.5 Entity-Relationship Diagram (the shop schema we use in code)

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : "appears in"
    CUSTOMERS {
        int id PK
        text name
        text email UK
        text created_at
    }
    PRODUCTS {
        int id PK
        text name
        int price_cents
        int stock
    }
    ORDERS {
        int id PK
        int customer_id FK
        text status
        text created_at
    }
    ORDER_ITEMS {
        int order_id PK
        int product_id PK
        int qty
        int unit_price_cents
    }
```

Cardinality notation: `||` exactly one, `o{` zero or many, `|{` one or many.

### C.6 MVCC: Readers and Writers Don't Block

```mermaid
sequenceDiagram
    participant A as Tx A (reader)
    participant Row as Row: balance
    participant B as Tx B (writer)
    A->>Row: BEGIN, read balance = 100 (snapshot S1)
    B->>Row: UPDATE balance = 150 (creates NEW version, old stays)
    B->>Row: COMMIT
    A->>Row: read again
    Note over A,Row: Repeatable Read: still 100 (snapshot S1)<br/>Read Committed: now 150 (new snapshot per statement)
```

### C.7 Where the Database Sits in a Production System

```mermaid
flowchart LR
    U[Users] --> LB[Load balancer]
    LB --> A1[App server 1]
    LB --> A2[App server 2]
    A1 --> P[(Connection pooler)]
    A2 --> P
    P --> Pri[(Primary DB<br/>reads + writes)]
    Pri -->|WAL streaming| R1[(Replica<br/>reads only)]
    Pri -->|archive| Bk[(Backups + WAL archive)]
    A1 -.cache lookups.-> Redis[(Redis cache)]
    A2 -.cache lookups.-> Redis
    subgraph priv["Private network"]
      P
      Pri
      R1
      Redis
    end
```

The database lives in a **private network**, unreachable from the internet. Only app servers can connect.

---

## D. Practical Coding

**Setup (free, no install beyond Python 3.9+).** `sqlite3` is in the standard library. Create a folder `db-lab/`, and save each example as a file or run it in order. Examples 1–8 use only the standard library; Example 9 needs `pip install sqlalchemy`. Check your SQLite version: `python -c "import sqlite3; print(sqlite3.sqlite_version)"`. This document uses `STRICT` tables (needs ≥ 3.37) and window functions (≥ 3.25). Run examples **in order** inside the same folder: later ones reuse `shop.db` from Example 1.

> **Conceptual vs production.** SQLite is excellent and production-grade for embedded/single-writer use. These examples teach principles that transfer to PostgreSQL; I flag differences.

### Example 1: Schema design with constraints

```python
# example-1: create shop.db with constraints and seed data
import sqlite3

DB_PATH = "shop.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id         INTEGER PRIMARY KEY,
    name       TEXT NOT NULL CHECK (length(name) > 0),
    email      TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
) STRICT;

CREATE TABLE IF NOT EXISTS products (
    id          INTEGER PRIMARY KEY,
    name        TEXT NOT NULL,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
    stock       INTEGER NOT NULL CHECK (stock >= 0)
) STRICT;

CREATE TABLE IF NOT EXISTS orders (
    id          INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE RESTRICT,
    status      TEXT NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending','paid','shipped','cancelled')),
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
) STRICT;

CREATE TABLE IF NOT EXISTS order_items (
    order_id         INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id       INTEGER NOT NULL REFERENCES products(id),
    qty              INTEGER NOT NULL CHECK (qty > 0),
    unit_price_cents INTEGER NOT NULL CHECK (unit_price_cents >= 0),
    PRIMARY KEY (order_id, product_id)
) STRICT;
"""

def connect(path: str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row            # access columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # OFF by default in SQLite, per connection!
    return conn

def init_db(conn: sqlite3.Connection) -> None:
    # Execute statements one by one so we control transactions explicitly.
    for stmt in filter(None, (s.strip() for s in SCHEMA.split(";"))):
        conn.execute(stmt)
    conn.commit()

def seed(conn: sqlite3.Connection) -> None:
    with conn:  # one transaction: commit on success, rollback on exception
        conn.executemany(
            "INSERT OR IGNORE INTO customers(id, name, email) VALUES (?, ?, ?)",
            [(1, "Aisha", "aisha@example.com"),
             (2, "Bruno", "bruno@example.com"),
             (3, "Chen",  "chen@example.com")],
        )
        conn.executemany(
            "INSERT OR IGNORE INTO products(id, name, price_cents, stock) VALUES (?, ?, ?, ?)",
            [(1, "Keyboard", 4999, 10), (2, "Mouse", 1999, 25), (3, "Monitor", 15999, 3)],
        )
        conn.executemany(
            "INSERT OR IGNORE INTO orders(id, customer_id, status, created_at) VALUES (?, ?, ?, ?)",
            [(1, 1, "paid",    "2026-01-05T10:00:00Z"),
             (2, 1, "shipped", "2026-02-10T12:30:00Z"),
             (3, 2, "pending", "2026-02-11T09:15:00Z")],
        )
        conn.executemany(
            "INSERT OR IGNORE INTO order_items(order_id, product_id, qty, unit_price_cents) VALUES (?, ?, ?, ?)",
            [(1, 1, 1, 4999), (1, 2, 2, 1999), (2, 3, 1, 15999), (3, 2, 1, 1999)],
        )

if __name__ == "__main__":
    conn = connect()
    init_db(conn)
    seed(conn)

    # Constraints in action: each of these is REJECTED by the database.
    bad_statements = [
        ("negative price", "INSERT INTO products(name, price_cents, stock) VALUES ('X', -5, 1)"),
        ("duplicate email", "INSERT INTO customers(name, email) VALUES ('Dup', 'aisha@example.com')"),
        ("orphan order", "INSERT INTO orders(customer_id) VALUES (999)"),
        ("bad status", "INSERT INTO orders(customer_id, status) VALUES (1, 'teleported')"),
    ]
    for label, sql in bad_statements:
        try:
            conn.execute(sql)
            print(f"UNEXPECTED: {label} accepted")
        except sqlite3.IntegrityError as e:
            print(f"rejected ({label}): {e}")
    conn.rollback()
    print("customers:", conn.execute("SELECT COUNT(*) FROM customers").fetchone()[0])
```

**Explanation and decisions.**
- `PRAGMA foreign_keys = ON` must be set **per connection** in SQLite; forgetting it silently disables foreign keys (a classic production bug). PostgreSQL always enforces them.
- `STRICT` makes SQLite enforce declared types. Timestamps are stored as ISO-8601 UTC text because SQLite has no native timestamp type.
- `with conn:` is a *transaction scope*, not a "close the connection" block. It commits if the block succeeds and rolls back if it raises.
- `INSERT OR IGNORE` makes seeding idempotent (SQLite-specific; PostgreSQL uses `ON CONFLICT DO NOTHING`).
- The rejected statements demonstrate the principle: **the database, not your Python code, is the last line of defence**.

**Common mistakes → corrections.**

| Mistake | Why it hurts | Fix |
|---|---|---|
| Price as `REAL` | Rounding errors accumulate | Integer cents or `NUMERIC` |
| Checking uniqueness in Python before insert | Race: two requests both pass | `UNIQUE` constraint, catch `IntegrityError` |
| No foreign keys "for flexibility" | Orphan rows accumulate silently | Declare them |
| Storing `total` on orders and on items without a plan | Values drift apart | Derive with `SUM`, or update in one transaction |

### Example 2: SQL you must be able to write

```python
# example-2: joins, aggregation, HAVING, CTE, window function, anti-join
import sqlite3

def connect(path="shop.db"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def show(title, rows):
    print(f"\n--- {title}")
    for r in rows:
        print(dict(r))

conn = connect()

# 1. INNER JOIN across 3 tables: line items with customer and product names
show("order lines", conn.execute("""
    SELECT o.id AS order_id, c.name AS customer, p.name AS product,
           oi.qty, oi.qty * oi.unit_price_cents AS line_cents
    FROM orders o
    JOIN customers c   ON c.id = o.customer_id
    JOIN order_items oi ON oi.order_id = o.id
    JOIN products p    ON p.id = oi.product_id
    ORDER BY o.id, p.name
"""))

# 2. GROUP BY + HAVING: customers who spent more than 10,000 cents (excluding cancelled)
show("big spenders", conn.execute("""
    SELECT c.name, SUM(oi.qty * oi.unit_price_cents) AS spent_cents
    FROM customers c
    JOIN orders o       ON o.customer_id = c.id AND o.status <> 'cancelled'
    JOIN order_items oi ON oi.order_id = o.id
    GROUP BY c.id, c.name
    HAVING SUM(oi.qty * oi.unit_price_cents) > 10000
"""))

# 3. LEFT JOIN anti-join: customers with NO orders (Chen)
show("customers without orders", conn.execute("""
    SELECT c.name
    FROM customers c
    LEFT JOIN orders o ON o.customer_id = c.id
    WHERE o.id IS NULL
"""))

# 4. CTE: order totals, then average of those totals
show("average order value", conn.execute("""
    WITH order_totals AS (
        SELECT order_id, SUM(qty * unit_price_cents) AS total_cents
        FROM order_items
        GROUP BY order_id
    )
    SELECT COUNT(*) AS orders, AVG(total_cents) AS avg_cents FROM order_totals
"""))

# 5. Window function: most recent order per customer (top-1 per group)
show("latest order per customer", conn.execute("""
    SELECT customer_id, id AS order_id, created_at
    FROM (
        SELECT o.*, ROW_NUMBER() OVER (
                   PARTITION BY customer_id ORDER BY created_at DESC) AS rn
        FROM orders o
    ) AS t
    WHERE rn = 1
    ORDER BY customer_id
"""))

# 6. Window function: running total of revenue over time
show("running revenue", conn.execute("""
    SELECT o.created_at,
           SUM(oi.qty * oi.unit_price_cents) AS order_cents,
           SUM(SUM(oi.qty * oi.unit_price_cents)) OVER (ORDER BY o.created_at) AS running_cents
    FROM orders o JOIN order_items oi ON oi.order_id = o.id
    GROUP BY o.id, o.created_at
    ORDER BY o.created_at
"""))
```

**Explanation.**
- Query 1 shows that the normalized design is reassembled with joins; every `JOIN` states the relationship in the `ON` clause.
- Query 2: the `status <> 'cancelled'` condition sits in the `ON` clause deliberately; `HAVING` filters *groups*, which `WHERE` cannot do because aggregates do not exist yet at `WHERE` time.
- Query 3 is the *anti-join* pattern: left join, then keep rows where the right side is `NULL`. (`NOT EXISTS` is an equivalent, often clearer alternative.)
- Query 5: `ROW_NUMBER() OVER (PARTITION BY ...)` numbers rows per customer; keeping `rn = 1` gives top-1 per group.
- Query 6 nests an aggregate inside a window: group first, then window across the grouped rows.

### Example 3: SQL injection: the vulnerability and the fix

```python
# example-3: SQL injection demonstration (run only against throwaway data)
import sqlite3

conn = sqlite3.connect("shop.db")
conn.row_factory = sqlite3.Row

def find_customer_UNSAFE(email: str):
    # VULNERABLE: user input is spliced into the SQL text
    sql = f"SELECT id, name FROM customers WHERE email = '{email}'"
    print("SQL sent:", sql)
    return conn.execute(sql).fetchall()

def find_customer_SAFE(email: str):
    # Parameterized: SQL text and data travel separately
    sql = "SELECT id, name FROM customers WHERE email = ?"
    return conn.execute(sql, (email,)).fetchall()

attack = "' OR '1'='1"
print("unsafe rows:", len(find_customer_UNSAFE(attack)))  # returns ALL customers
print("safe rows:  ", len(find_customer_SAFE(attack)))    # returns 0

# Parameters protect VALUES, not identifiers. For dynamic column/table names, use an allowlist:
ALLOWED_SORT = {"name", "created_at"}
def list_customers(sort_by: str):
    if sort_by not in ALLOWED_SORT:
        raise ValueError("invalid sort column")
    return conn.execute(f"SELECT name FROM customers ORDER BY {sort_by}").fetchall()

print([r["name"] for r in list_customers("name")])
```

**Why it works.** In the unsafe version the quote in the input *closes* the string literal and `OR '1'='1'` becomes SQL logic. With a placeholder, the driver sends the statement structure and the value separately, so the value can never be interpreted as SQL. Placeholders cannot be used for table or column names, which is why the allowlist pattern exists. ORMs parameterize for you, but raw-SQL escape hatches (`text(f"...")`) reintroduce the bug.

### Example 4: Transactions: an atomic, concurrency-aware order

```python
# example-4: place_order is all-or-nothing and cannot oversell
import sqlite3

class OutOfStock(Exception):
    pass

def connect(path="shop.db"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def place_order(conn, customer_id: int, items: list[tuple[int, int]]) -> int:
    """items = [(product_id, qty), ...]. Returns new order id."""
    with conn:  # BEGIN ... COMMIT, or ROLLBACK if anything raises
        cur = conn.execute("INSERT INTO orders(customer_id) VALUES (?)", (customer_id,))
        order_id = cur.lastrowid
        for product_id, qty in items:
            # Atomic check-and-decrement in ONE statement: no read-then-write race.
            res = conn.execute(
                "UPDATE products SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (qty, product_id, qty),
            )
            if res.rowcount == 0:
                raise OutOfStock(f"product {product_id}: insufficient stock for qty {qty}")
            # Snapshot the price at purchase time into the order line.
            conn.execute(
                """INSERT INTO order_items(order_id, product_id, qty, unit_price_cents)
                   SELECT ?, id, ?, price_cents FROM products WHERE id = ?""",
                (order_id, qty, product_id),
            )
    return order_id

if __name__ == "__main__":
    conn = connect()
    before = conn.execute("SELECT id, stock FROM products ORDER BY id").fetchall()
    print("stock before:", [tuple(r) for r in before])

    oid = place_order(conn, 2, [(1, 2), (2, 1)])
    print("order placed:", oid)

    n_orders = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    try:
        # Second line item fails (only 3 monitors in stock originally) -> whole order rolls back
        place_order(conn, 2, [(1, 1), (3, 99)])
    except OutOfStock as e:
        print("rejected:", e)
    assert conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0] == n_orders, "order row leaked!"
    after = conn.execute("SELECT id, stock FROM products ORDER BY id").fetchall()
    print("stock after: ", [tuple(r) for r in after])
```

**Explanation.**
- *Atomicity:* the failed order inserted a row into `orders` and decremented the keyboard stock *before* the monitor line failed. Rollback undoes all of it; the assertion proves no partial order remains.
- *Concurrency:* `UPDATE ... SET stock = stock - ? WHERE stock >= ?` performs check and change as one atomic operation. The anti-pattern (`SELECT stock` → check in Python → `UPDATE stock = new_value`) lets two requests both see "1 left" and both sell it. The `CHECK (stock >= 0)` constraint is the backstop.
- The price is copied into `order_items` so later price changes do not rewrite history.
- In PostgreSQL the same function works with a pooled connection; add retry handling for serialization failures/deadlocks if you raise the isolation level.

### Example 5: Indexes: measure, don't guess

```python
# example-5: effect of an index, proven with EXPLAIN QUERY PLAN and timing
import random
import sqlite3
import time

conn = sqlite3.connect(":memory:")
conn.execute("""CREATE TABLE events (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL,
    kind TEXT NOT NULL, created_at TEXT NOT NULL) STRICT""")

random.seed(42)
kinds = ["login", "view", "click", "purchase"]
rows = [(random.randint(1, 50_000), random.choice(kinds), f"2026-01-{random.randint(1, 28):02d}")
        for _ in range(300_000)]
with conn:
    conn.executemany("INSERT INTO events(user_id, kind, created_at) VALUES (?, ?, ?)", rows)

QUERY = "SELECT COUNT(*) FROM events WHERE user_id = ?"

def plan(sql, params):
    return [r[3] for r in conn.execute("EXPLAIN QUERY PLAN " + sql, params)]

def timed(sql, params, repeat=200):
    t = time.perf_counter()
    for _ in range(repeat):
        conn.execute(sql, params).fetchone()
    return (time.perf_counter() - t) / repeat * 1000  # ms per query

print("BEFORE plan:", plan(QUERY, (1234,)))
print(f"BEFORE: {timed(QUERY, (1234,), repeat=20):.3f} ms/query")

conn.execute("CREATE INDEX idx_events_user ON events(user_id)")
print("AFTER plan: ", plan(QUERY, (1234,)))
print(f"AFTER:  {timed(QUERY, (1234,)):.4f} ms/query")

# Composite index and the leftmost-prefix rule
conn.execute("CREATE INDEX idx_events_kind_date ON events(kind, created_at)")
print("kind only:        ", plan("SELECT COUNT(*) FROM events WHERE kind = ?", ("login",)))
print("kind + date:      ", plan("SELECT COUNT(*) FROM events WHERE kind = ? AND created_at = ?", ("login", "2026-01-05")))
print("date only (no prefix):", plan("SELECT COUNT(*) FROM events WHERE created_at = ?", ("2026-01-05",)))

# Function on the column defeats a plain index
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT NOT NULL)")
conn.execute("CREATE INDEX idx_users_email ON users(email)")
print("lower(email) plain index:", plan("SELECT id FROM users WHERE lower(email) = ?", ("a@x.com",)))
conn.execute("CREATE INDEX idx_users_email_lower ON users(lower(email))")
print("lower(email) expr index: ", plan("SELECT id FROM users WHERE lower(email) = ?", ("a@x.com",)))
```

**What to observe.** Before: `SCAN events` (reads every row). After: `SEARCH events USING COVERING INDEX idx_events_user` (SQLite reports *covering* because the query only needs `user_id`, which is in the index). Time drops by orders of magnitude. The composite index *seeks* (`SEARCH`) for `kind` and for `kind + created_at`; for `created_at` alone SQLite can only `SCAN` the whole index (it reads every index entry instead of jumping to the right place, which is leftmost-prefix in action; in a big table you would want a separate index led by `created_at`). Finally, the plain index cannot serve `lower(email)` (`SCAN users`), while an expression index on `lower(email)` can. Exact timings depend on your machine; the *pattern* is what matters. In PostgreSQL you would use `EXPLAIN (ANALYZE, BUFFERS)` for the same exercise.

### Example 6: The N+1 query problem

```python
# example-6: N+1 vs a single JOIN, measured by counting statements
import sqlite3

conn = sqlite3.connect("shop.db")
conn.row_factory = sqlite3.Row

class Counter:
    n = 0
counter = Counter()
conn.set_trace_callback(lambda sql: setattr(counter, "n", counter.n + 1))

# N+1: 1 query for orders, then 1 query PER order for its customer
counter.n = 0
orders = conn.execute("SELECT id, customer_id FROM orders").fetchall()
result_slow = []
for o in orders:
    cust = conn.execute("SELECT name FROM customers WHERE id = ?", (o["customer_id"],)).fetchone()
    result_slow.append((o["id"], cust["name"]))
print("N+1 approach statements:", counter.n)

# Fix: one set-based query
counter.n = 0
result_fast = [tuple(r) for r in conn.execute(
    "SELECT o.id, c.name FROM orders o JOIN customers c ON c.id = o.customer_id")]
print("JOIN approach statements:", counter.n)
assert sorted(result_slow) == sorted(result_fast)
```

**Why it matters.** With 3 orders, the difference is trivial. With 10,000 orders and a network round trip of 1 ms per query, N+1 costs 10 seconds versus ~one query. ORMs often cause this invisibly via *lazy loading*; the fix there is eager loading (`selectinload`/`joinedload` in SQLAlchemy, `select_related`/`prefetch_related` in Django).

### Example 7: Optimistic locking (preventing lost updates)

```python
# example-7: version column prevents two editors overwriting each other
import sqlite3

conn = sqlite3.connect(":memory:")
conn.row_factory = sqlite3.Row
conn.execute("""CREATE TABLE documents (
    id INTEGER PRIMARY KEY, body TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1) STRICT""")
conn.execute("INSERT INTO documents(id, body) VALUES (1, 'v1 text')")
conn.commit()

class ConflictError(Exception):
    pass

def read_doc(doc_id):
    r = conn.execute("SELECT body, version FROM documents WHERE id = ?", (doc_id,)).fetchone()
    return r["body"], r["version"]

def save_doc(doc_id, new_body, expected_version):
    with conn:
        res = conn.execute(
            """UPDATE documents SET body = ?, version = version + 1
               WHERE id = ? AND version = ?""",
            (new_body, doc_id, expected_version),
        )
        if res.rowcount == 0:
            raise ConflictError("document changed since you loaded it")

# Two users load the same version
body_a, ver_a = read_doc(1)
body_b, ver_b = read_doc(1)

save_doc(1, body_a + " + edit by A", ver_a)      # succeeds, version -> 2
try:
    save_doc(1, body_b + " + edit by B", ver_b)  # stale version -> rejected
except ConflictError as e:
    print("B rejected:", e)
print(read_doc(1))
```

**Explanation.** `WHERE version = ?` turns the write into a *compare-and-swap*: it only succeeds if nobody changed the row since you read it. The caller then reloads and re-applies (or asks the user to merge). This is how HTTP `ETag`/`If-Match`, many ORMs' version columns, and "edit conflict" screens work.

### Example 8: A minimal migration runner

```python
# example-8: versioned, ordered, transactional migrations
import sqlite3

MIGRATIONS = [
    (1, "create notes", ["""CREATE TABLE notes (
            id INTEGER PRIMARY KEY, body TEXT NOT NULL) STRICT"""]),
    (2, "add created_at (expand step)", [
        "ALTER TABLE notes ADD COLUMN created_at TEXT",
        "UPDATE notes SET created_at = strftime('%Y-%m-%dT%H:%M:%SZ','now') WHERE created_at IS NULL"]),
    (3, "index for recency queries", ["CREATE INDEX idx_notes_created ON notes(created_at)"]),
]

def migrate(path: str) -> list[int]:
    # isolation_level=None => autocommit mode, so WE control BEGIN/COMMIT explicitly.
    conn = sqlite3.connect(path, isolation_level=None)
    conn.execute("""CREATE TABLE IF NOT EXISTS schema_migrations (
        version INTEGER PRIMARY KEY, name TEXT NOT NULL,
        applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))) STRICT""")
    applied = {r[0] for r in conn.execute("SELECT version FROM schema_migrations")}
    ran = []
    for version, name, statements in sorted(MIGRATIONS):
        if version in applied:
            continue
        conn.execute("BEGIN IMMEDIATE")   # take the write lock; one migrator at a time
        try:
            for stmt in statements:
                conn.execute(stmt)
            conn.execute("INSERT INTO schema_migrations(version, name) VALUES (?, ?)", (version, name))
            conn.execute("COMMIT")
            ran.append(version)
        except Exception:
            conn.execute("ROLLBACK")      # schema + bookkeeping change together or not at all
            raise
    conn.close()
    return ran

if __name__ == "__main__":
    import os, tempfile
    path = os.path.join(tempfile.mkdtemp(), "mig.db")
    print("first run applied: ", migrate(path))   # [1, 2, 3]
    print("second run applied:", migrate(path))   # []  (idempotent)
```

**Explanation.** Idempotence (running twice changes nothing the second time) and *recording what was applied in the same transaction as the change* are the two properties every migration tool provides. SQLite and PostgreSQL support transactional DDL, so a failed migration leaves no half-applied schema; MySQL does not (DDL causes implicit commits), a real operational difference. Real projects use Alembic; understanding this mechanism lets you debug it.

### Example 9: SQLAlchemy (Core and ORM), and looking at the SQL

```python
# example-9: SQLAlchemy 2.x: Core with bound parameters, ORM with eager loading
# pip install sqlalchemy
from sqlalchemy import ForeignKey, String, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship, selectinload

engine = create_engine("sqlite:///:memory:", echo=False)  # set echo=True to print every SQL statement

class Base(DeclarativeBase):
    pass

class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    orders: Mapped[list["Order"]] = relationship(back_populates="customer")

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id"))
    total_cents: Mapped[int]
    customer: Mapped["Customer"] = relationship(back_populates="orders")

Base.metadata.create_all(engine)

with Session(engine) as session:
    with session.begin():  # transaction: commit on success, rollback on exception
        session.add_all([
            Customer(name="Aisha", orders=[Order(total_cents=4999), Order(total_cents=1250)]),
            Customer(name="Bruno", orders=[Order(total_cents=900)]),
        ])

    # ORM query with eager loading (avoids N+1)
    stmt = select(Customer).options(selectinload(Customer.orders)).order_by(Customer.name)
    for c in session.scalars(stmt):
        print(c.name, [o.total_cents for o in c.orders])

    # Core-style raw SQL with a bound parameter (still safe: never f-string user input)
    rows = session.execute(text("SELECT name FROM customers WHERE id = :id"), {"id": 1}).all()
    print(rows)
```

**Explanation.** `Mapped[...]` annotations are SQLAlchemy 2.0 style. `session.begin()` expresses the transaction boundary explicitly. `selectinload` issues one extra `SELECT ... WHERE customer_id IN (...)` instead of one per customer. `text()` with `:id` placeholders keeps parameters bound. Turn on `echo=True` regularly: an engineer who never reads the generated SQL cannot find N+1 or missing-index problems.

### Conceptual: PostgreSQL patterns (not executed here; try them in Docker, see Section E)

```python
# CONCEPTUAL (requires: pip install "psycopg[binary]" and a running PostgreSQL)
import time
import psycopg
from psycopg import errors

DSN = "postgresql://app_user:CHANGE_ME@localhost:5432/shop"  # real systems read this from the environment (Topic 04)

def transfer(conn, src: int, dst: int, amount_cents: int) -> None:
    with conn.transaction():
        # Lock in a consistent order (lowest id first) to prevent deadlocks
        for acct in sorted((src, dst)):
            conn.execute("SELECT 1 FROM accounts WHERE id = %s FOR UPDATE", (acct,))
        cur = conn.execute(
            "UPDATE accounts SET balance_cents = balance_cents - %s "
            "WHERE id = %s AND balance_cents >= %s", (amount_cents, src, amount_cents))
        if cur.rowcount == 0:
            raise ValueError("insufficient funds")
        conn.execute("UPDATE accounts SET balance_cents = balance_cents + %s WHERE id = %s",
                     (amount_cents, dst))

def with_retry(fn, attempts=5):
    """Retry transient concurrency failures: required under SERIALIZABLE, wise everywhere."""
    for i in range(attempts):
        try:
            return fn()
        except (errors.SerializationFailure, errors.DeadlockDetected):
            time.sleep(0.05 * (2 ** i))  # exponential backoff
    raise RuntimeError("gave up after retries")

with psycopg.connect(DSN) as conn:
    with_retry(lambda: transfer(conn, 1, 2, 5_00))
```

Notes: `%s` is psycopg's placeholder style (it still sends parameters separately; it is *not* Python string formatting). `FOR UPDATE` on both rows in sorted order is the deadlock-avoidance rule from B.11. The retry wrapper is mandatory with `SERIALIZABLE` isolation because PostgreSQL *will* abort some transactions to preserve correctness.

### Reading a PostgreSQL plan (conceptual)

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT * FROM orders WHERE customer_id = 42 ORDER BY created_at DESC LIMIT 10;
-- Typical fix for this access pattern: one composite index serving filter + sort
CREATE INDEX CONCURRENTLY idx_orders_customer_created ON orders (customer_id, created_at DESC);
ANALYZE orders;  -- refresh planner statistics
```
Look for: `Index Scan using idx_orders_customer_created` and no separate `Sort` node (the index already delivers rows in order); compare `rows=` estimate vs actual.

---

## E. Tools and Technologies

Free-tier offerings and their limits change; treat any "free tier" statement below as "verify on the vendor's pricing page before relying on it."

### PostgreSQL
- **What:** Open-source, standards-focused relational database with strong transactional guarantees, rich types (`JSONB`, arrays, ranges), extensions (PostGIS, pgvector), and advanced features (window functions, partial/expression indexes, row-level security).
- **Why engineers use it:** Correctness, extensibility, and a huge ecosystem; the usual default choice for new backend systems.
- **When to use:** General-purpose OLTP, products that may later need JSON, geospatial, or vector search without adding more databases.
- **Advantages:** MVCC with strong isolation options, excellent documentation, transactional DDL, free and open source.
- **Limitations:** Process-per-connection model needs pooling at scale; `VACUUM`/bloat management; write scaling beyond one primary requires partitioning/sharding design.
- **Start free:** Run locally with Docker: `docker run --name pg-lab -e POSTGRES_PASSWORD=devonly -p 127.0.0.1:5432:5432 -d postgres:16`, then `docker exec -it pg-lab psql -U postgres`. (Binding to `127.0.0.1` keeps it off your network. The weak password is acceptable *only* for a throwaway local container.) Or install from the official site.

### SQLite
- **What:** A serverless, file-based SQL engine embedded in your process; the most widely deployed database in the world (phones, browsers, apps).
- **Why:** Zero setup, fast for local reads, single file is trivially portable and testable.
- **When:** Learning, prototypes, mobile/desktop apps, small/medium sites with a single writer, test suites, edge caches.
- **Advantages:** Reliable, ACID, in the Python standard library.
- **Limitations:** One writer at a time, no network access (you can't connect from many app servers), fewer types and `ALTER` features, looser typing unless `STRICT`.
- **Start free:** Already installed with Python (`import sqlite3`); the `sqlite3` CLI is optional.

### MySQL / MariaDB
- **What:** Widely used open-source relational databases (the "M" in LAMP).
- **Why:** Ubiquitous hosting support, mature replication, large operations community.
- **When:** Existing ecosystems (WordPress, many legacy stacks) or teams with MySQL expertise.
- **Advantages:** Simple to operate, mature.
- **Limitations:** Behavioural differences from PostgreSQL (default Repeatable Read semantics, implicit commits on DDL, historically fewer advanced SQL features).
- **Start free:** Docker image `mysql` or `mariadb`.

### Redis
- **What:** In-memory key-value data store with data structures (strings, hashes, lists, sets, sorted sets, streams).
- **Why:** Sub-millisecond reads for caching, sessions, rate limiting, leaderboards, queues.
- **When:** To *offload* hot reads from your primary DB, or for ephemeral data. Not a replacement for your system of record unless you deliberately configure persistence and accept the trade-offs.
- **Advantages:** Extremely fast, simple model.
- **Limitations:** Memory-bound cost; limited querying; durability must be configured (RDB snapshots / AOF) and still differs from a relational WAL guarantee.
- **Start free:** Docker image `redis`, Python client `redis-py`.

### MongoDB
- **What:** Document database storing BSON/JSON-like documents.
- **Why:** Flexible schema, natural fit for nested, read-as-a-unit data.
- **When:** Content, catalogs, event payloads with variable shape and few cross-document relationships.
- **Advantages:** Horizontal scaling story, developer-friendly for evolving shapes.
- **Limitations:** Relationship-heavy data becomes manual joins or duplication; "schema-less" still means an implicit schema in your code. Transactions exist but have performance and design implications.
- **Start free:** Docker image, or a managed free tier (verify current limits).

### psql, DBeaver, pgAdmin (clients)
- **What:** `psql` is PostgreSQL's CLI; DBeaver (multi-database GUI) and pgAdmin (PostgreSQL GUI) are graphical clients.
- **Why:** Inspect schemas, run queries, view plans, debug production-like data safely.
- **When:** Daily. Learn `psql` basics (`\dt`, `\d table`, `\x`, `\timing`, `\i file.sql`) because it's available everywhere including servers.
- **Advantages:** Free; DBeaver Community works across engines.
- **Limitations:** GUI convenience can hide the SQL you should learn; never leave admin tools exposed publicly.
- **Start free:** Download from official sites.

### SQLAlchemy and Alembic
- **What:** SQLAlchemy: Python SQL toolkit and ORM (also provides connection pooling). Alembic: its migration tool.
- **Why:** De-facto standard in Python backends (FastAPI, Flask), works with PostgreSQL, MySQL, SQLite and more.
- **When:** Any Python service with a relational database.
- **Advantages:** Explicit transaction control, Core + ORM layers, autogenerated migrations.
- **Limitations:** Steep learning curve; autogenerate migrations need human review; session lifecycle mistakes are common.
- **Start free:** `pip install sqlalchemy alembic`; official tutorials (Section L).

### PgBouncer (and psycopg_pool)
- **What:** PgBouncer is a lightweight external connection pooler for PostgreSQL; `psycopg_pool` is an in-process pool.
- **Why:** Many app instances × many connections can overwhelm PostgreSQL; pooling multiplexes them.
- **When:** When connection counts approach server limits, serverless or highly horizontal deployments.
- **Advantages:** Lower memory pressure, faster connection reuse.
- **Limitations:** In *transaction pooling* mode, session-level features (session variables, some prepared-statement/advisory-lock patterns) do not behave as in a dedicated connection.
- **Start free:** Open source; Docker images exist.

### DuckDB
- **What:** An embedded, columnar analytical database ("SQLite for analytics").
- **Why:** Run fast OLAP queries on CSV/Parquet files locally without a server.
- **When:** Data analysis, ETL prototypes, keeping analytics away from the OLTP database.
- **Limitations:** Not designed for high-concurrency transactional workloads.
- **Start free:** `pip install duckdb`.

### Managed PostgreSQL (e.g., Supabase, Neon)
- **What:** Hosted PostgreSQL where the provider runs backups, upgrades, and infrastructure; some add auth/APIs on top.
- **Why:** Skip operations while learning or for small projects.
- **When:** Side projects, prototypes, small production apps.
- **Advantages:** Fast to start; real PostgreSQL, so skills transfer.
- **Limitations:** Free tiers have usage caps, can pause/limit inactive projects, and have connection limits; vendor features (auto-generated APIs, hosted auth) can create lock-in; you still must understand schema design, indexes, and security (for Supabase specifically, **Row Level Security policies** are central to safety; see Section G).
- **Start free:** Both advertise free plans; confirm current terms on their sites.

---

## F. Real-World Engineering Scenarios

### Scenario 1: "The orders page takes 8 seconds"

**Situation.** An e-commerce dashboard endpoint listing a customer's recent orders was fast in testing and is now slow in production (50M rows in `orders`).

**How an experienced engineer approaches it.**
1. **Measure, don't guess.** Find the slow query via application tracing or the database's slow-query log / `pg_stat_statements`. Reproduce it with production-like data.
2. **Read the plan.** `EXPLAIN (ANALYZE, BUFFERS)`. Typical finding: `Seq Scan on orders` filtering by `customer_id`, then a `Sort`.
3. **Fix the access path.** Composite index `(customer_id, created_at DESC)` serves the filter *and* the ordering, so no sort is needed. Create it with `CREATE INDEX CONCURRENTLY` to avoid blocking writes.
4. **Check for N+1.** The endpoint then loads items per order in a loop: replace with one joined or `IN (...)` query.
5. **Replace `OFFSET` pagination.** `OFFSET 100000` still reads and discards 100,000 rows. Use *keyset pagination*: `WHERE (created_at, id) < (:last_created_at, :last_id) ORDER BY created_at DESC, id DESC LIMIT 20`.
6. **Verify and guard.** Re-run `EXPLAIN ANALYZE`, compare timings, add a test or alert on endpoint latency.
**Lesson:** the sequence is *measure → explain → targeted fix → verify*; "add more servers" would have hidden the problem at 10× the cost.

### Scenario 2: Overselling during a flash sale

**Situation.** 100 units are in stock; 500 customers click "Buy" within seconds. The next morning, 130 orders exist.

**Root cause.** The code did `SELECT stock`, checked `stock > 0` in Python, then `UPDATE`. Between read and write, many requests saw the same value (a lost-update/race condition).

**Approach.**
1. Make the invariant **database-enforced**: `CHECK (stock >= 0)`.
2. Make the operation **atomic**: `UPDATE products SET stock = stock - 1 WHERE id = :id AND stock > 0`; if `rowcount = 0`, report sold out (Example 4).
3. For seat-style inventory (each unit unique), use a **partial unique index** so a seat can have only one active booking, and let the loser of a race receive a unique-violation to translate into "seat taken."
4. Make client retries safe with an **idempotency key** column (`UNIQUE`) so a double-click or network retry cannot create two orders.
5. Under heavy contention on one hot row, keep transactions tiny, and consider a queue to serialize purchases rather than letting thousands of requests fight for one lock.
**Lesson:** correctness lives in the database; application checks are only for friendly error messages.

### Scenario 3: Changing a column on a huge, live table

**Situation.** Split `users.full_name` into `first_name` and `last_name` on a 200M-row table with zero downtime.

**Approach (expand/contract).**
1. **Expand:** `ALTER TABLE users ADD COLUMN first_name text, ADD COLUMN last_name text;` (nullable: adding nullable columns without defaults is a fast metadata change in modern PostgreSQL).
2. **Deploy code** that writes both old and new columns.
3. **Backfill in small batches** (e.g., 10,000 rows per transaction, with brief pauses) to avoid long locks, replication lag, and bloat.
4. **Switch reads** to new columns once verified; keep old column as fallback for a release.
5. **Contract:** after a stable period, drop `full_name` in a later migration.
6. Set `lock_timeout` on DDL so a migration that can't get its lock fails fast instead of queuing behind a long transaction and blocking every request behind it.
**Lesson:** production schema changes are choreographed across code and database releases; each step must be safe to deploy (and roll back) on its own.

### Scenario 4: Analytics queries are slowing down checkout

**Situation.** A monthly-revenue report scans the entire `orders` table and competes with customer traffic.

**Approach.** (1) Confirm via monitoring that the report is the cause (CPU, I/O, lock waits). (2) Short-term: run it off-peak with a statement timeout, or against a **read replica** (accepting replication lag). (3) Medium-term: pre-aggregate into a summary table or **materialized view** refreshed on a schedule. (4) Long-term: export to a warehouse or DuckDB/ClickHouse for analytics. **Lesson:** OLTP and OLAP workloads have opposing needs; separate them before they harm each other.

---

## G. Security and Best Practices

> Scope note: encryption algorithms (Topic 02), password hashing and sessions (Topic 03), secret storage (Topic 04), and the wider web-attack landscape (Topic 05) get their own topics. Here is only what is specific to *databases*.

### G.1 SQL injection (the #1 database-facing vulnerability)
- **Always** use parameterized queries/prepared statements for *values* (Example 3). Never build SQL by string concatenation, f-strings, `%` or `.format()` with external input.
- For dynamic identifiers (sort column, table name) use an **allowlist** mapping.
- Validate input *in addition* (types, lengths), but treat validation as defence-in-depth, not the fix.
- ORMs are safe by default; raw-SQL escape hatches are not.

### G.2 Least privilege
Use separate database roles for separate duties:

| Role | Rights | Used by |
|---|---|---|
| `migrator` | DDL (create/alter) | CI/CD migration step only |
| `app_user` | `SELECT/INSERT/UPDATE/DELETE` on needed tables | Running application |
| `readonly_analytics` | `SELECT` only (ideally on a replica) | BI tools, analysts |
| superuser (`postgres`) | Everything | Humans in emergencies; never the app |

```sql
-- PostgreSQL sketch (placeholders; real passwords come from a secrets manager, Topic 04)
CREATE ROLE app_user LOGIN PASSWORD 'REPLACE_ME';
GRANT CONNECT ON DATABASE shop TO app_user;
GRANT USAGE ON SCHEMA public TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_user;
-- Future tables created by the migrator role get the same grants automatically:
ALTER DEFAULT PRIVILEGES FOR ROLE migrator IN SCHEMA public
  GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_user;
```
Why: if the app is compromised via an injection bug, the attacker inherits only `app_user`'s rights, not the ability to `DROP TABLE` or read other schemas.

### G.3 Network and transport
- The database must **not** be reachable from the public internet. Place it in a private network/VPC; allow only app servers (firewall/security groups).
- Require TLS for client connections (in PostgreSQL, `sslmode=verify-full` on the client verifies the server certificate and hostname).
- Never leave default accounts/passwords or an open port (a publicly exposed default MongoDB/Redis/Elasticsearch instance has caused numerous real-world breaches).

### G.4 Sensitive data
- **Never store plaintext passwords.** Store only a slow, salted password hash (done properly in Topic 03). Do not invent your own scheme.
- Minimize what you collect; the safest data is data you do not have. Separate sensitive columns (or tables) so fewer roles can read them.
- Never log full query parameters or rows containing PII/secrets; query logs and error messages are a common leak path.
- Encryption at rest (disk/volume/managed-service encryption) protects against stolen disks and backups, not against a compromised app; column-level encryption is for specific high-value fields. Details in Topic 02.
- Backups contain everything the database contains: encrypt them, restrict access, and test deletion/retention policies (relevant to privacy regulations such as GDPR).

### G.5 Row-Level Security (multi-tenant isolation, PostgreSQL)
```sql
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON orders
  USING (tenant_id = current_setting('app.tenant_id')::int);
```
Policies filter rows per session so a forgotten `WHERE tenant_id = ...` in application code cannot leak another tenant's data. Caveats: table owners and superusers bypass RLS unless you use `FORCE ROW LEVEL SECURITY`; policies must be tested; and with transaction-level poolers, set the session variable with `SET LOCAL` inside each transaction. If you use a platform built around PostgreSQL's RLS (Supabase is the common example), tables exposed through its auto-generated API **without correct policies can be readable by anyone with the public key**; treat RLS as mandatory, not optional.

### G.6 Operational best practices checklist
- [ ] All schema changes via version-controlled migrations; reviewed like code.
- [ ] Constraints (PK, FK, UNIQUE, NOT NULL, CHECK) express every invariant you can.
- [ ] Money as integers/`NUMERIC`; timestamps in UTC with time zone.
- [ ] Every foreign key column that you join or filter on is indexed (PostgreSQL does *not* auto-index FKs).
- [ ] Statement and lock timeouts configured; slow-query logging on.
- [ ] Short transactions; no network calls or user waits inside a transaction.
- [ ] Retries (with backoff) for deadlocks/serialization failures.
- [ ] Automated backups **and** a rehearsed restore.
- [ ] Monitoring: connections, replication lag, disk, slow queries, locks (full treatment in Topic 13).

---

## H. Hands-On Exercises

Rules: attempt each **without AI assistance first**. Write down your *prediction* before running a query, because the gap between prediction and result is where learning happens. Solutions are deliberately not provided; use `HINT` or `EVALUATE` when stuck or when you want critique.

### Beginner (5)

**B1. Library schema.** Design tables `books`, `members`, `loans` for a library. Include primary keys, foreign keys, `NOT NULL`, a `CHECK` that `due_date >= loaned_at`, and a rule that a member can't borrow the same book copy twice at once.
*Expected outcome:* a `.sql` file that runs cleanly in SQLite; at least 4 invalid inserts that you prove are rejected.
*Hint:* does a "book" mean the title or a physical copy? That is a modelling decision; you may need `book_copies`.

**B2. Basic querying.** Using `shop.db`, write queries for: products under 5000 cents sorted by price; the 2 most expensive products; customers whose name starts with "A"; distinct order statuses; orders in February 2026.
*Expected outcome:* correct rows; explain why `LIMIT` without `ORDER BY` is not meaningful.
*Hint:* date range with `>=` and `<` on ISO strings.

**B3. Break it on purpose.** Predict the exact error, then try: inserting a duplicate primary key; deleting a customer who has orders; setting stock to −1; inserting an order item for a product that doesn't exist; inserting `NULL` in a `NOT NULL` column.
*Expected outcome:* five error messages, each mapped to the constraint responsible.
*Hint:* one of these behaves differently if you forget `PRAGMA foreign_keys = ON`; find out which and why.

**B4. NULL traps.** Create a table with a nullable column. Predict, then run: `WHERE x = NULL`, `WHERE x <> 5`, `COUNT(x)` vs `COUNT(*)`, `SELECT NULL = NULL`, `AVG(x)` with NULLs.
*Expected outcome:* a short written note explaining each result using "NULL means unknown."
*Hint:* three-valued logic: true / false / unknown; `WHERE` keeps only *true*.

**B5. Inner vs left joins.** List all products that have *never* been ordered, then all customers with their number of orders (including zero).
*Expected outcome:* two queries, one anti-join and one `LEFT JOIN` + `COUNT(o.id)`.
*Hint:* `COUNT(*)` vs `COUNT(o.id)` matters after a left join.

### Intermediate (5)

**I1. Normalize a mess.** Given `sales(sale_id, customer_name, customer_phone1, customer_phone2, product_name, product_category, category_manager, unit_price, qty, sale_date)`, identify each normal-form violation, produce a 3NF schema, and draw it as a Mermaid ER diagram.
*Expected outcome:* ≥ 4 tables; phones in their own table; explanation for where `unit_price` lives and why.
*Hint:* ask "what does this column depend on?" for each column; `category_manager` depends on category, not product.

**I2. Index experiment.** Generate ≥ 1,000,000 rows. Choose three realistic queries (equality, range, sort + limit). For each, record plan and timing before and after indexing; then find a case where your index is **not** used and explain why.
*Expected outcome:* a table of before/after timings, plan screenshots or text, and a written explanation of one ignored index.
*Hint:* try a function on the column, a very low-selectivity column (like a boolean), or a leading wildcard.

**I3. Analytics with windows.** (a) Top 2 products by revenue per category. (b) Month-over-month revenue growth percentage using `LAG`. (c) A 3-order moving average per customer.
*Expected outcome:* three queries, verified against a hand-computed small dataset.
*Hint:* `ROW_NUMBER` vs `RANK` differ when there are ties: test with tied values.

**I4. Atomic transfer with fault injection.** Implement `transfer(src, dst, amount)` on an `accounts` table with `CHECK (balance_cents >= 0)`. Add a test that raises an exception *between* the debit and credit and proves nothing changed. Add a test proving total money is conserved after 1,000 random transfers.
*Expected outcome:* passing pytest suite.
*Hint:* the invariant is `SUM(balance_cents)` constant; assert it.

**I5. Kill an N+1.** In SQLAlchemy with `echo=True`, build a model with `Author → Book` relationships, write a loop that triggers N+1, count statements, fix with `selectinload`, and show the new count.
*Expected outcome:* before/after statement counts in your README.
*Hint:* lazy loading triggers a query on first attribute access of the relationship.

### Advanced (3)

**A1. Reproduce concurrency anomalies in PostgreSQL.** Using two `psql` sessions (Docker), at Read Committed reproduce a **lost update** with read-in-app-then-write logic; fix it three ways (atomic `UPDATE`, `SELECT ... FOR UPDATE`, `SERIALIZABLE` with retry). Then reproduce **write skew** (two on-call doctors both go off-call) at Repeatable Read and fix it.
*Expected outcome:* a transcript for each anomaly (interleaving, result) and each fix, with a written explanation of *why* the fix works.
*Hint:* open `BEGIN;` in both sessions and alternate statements manually; write skew requires each transaction to *read* the set and *write a different row*.

**A2. Create and resolve a deadlock.** Make two sessions deadlock on two rows, read the PostgreSQL error and server log, then eliminate it by consistent lock ordering.
*Expected outcome:* reproduction steps, the error text, the fixed procedure, and a stress test (threads) showing zero deadlocks after the fix.
*Hint:* T1 locks row 1 then 2; T2 locks row 2 then 1.

**A3. Zero-downtime migration.** On a 1M-row table in PostgreSQL, split a column using expand/contract with Alembic migrations. Run a continuous background load (a script issuing reads/writes) during the migration and record the maximum observed query latency and any errors.
*Expected outcome:* four migrations (expand, backfill-in-batches, switch, contract) and a latency report proving no blocking.
*Hint:* batch by primary-key ranges; set `lock_timeout`; use `CREATE INDEX CONCURRENTLY` (Alembic needs autocommit for it).

---

## I. Practical Project

### Project: **TicketRush**: a concurrency-safe event ticketing database and booking core

### I.1 Problem statement
Build the data layer and booking logic for an event-ticketing service. Thousands of users compete for a limited number of seats. The system must **never sell a seat twice**, must tolerate client retries and crashes, and must stay fast under load. The point is *database engineering*; a web UI is optional.

### I.2 Requirements

**Functional**
1. Organizers create events with a venue, start time, and seats (section, row, number).
2. Customers browse upcoming events and see seat availability.
3. A customer **holds** a seat for 10 minutes, then **confirms** (pays) or the hold expires and the seat returns to the pool.
4. Cancelling a confirmed booking frees the seat and records a refund record.
5. Every booking attempt carries an **idempotency key**: retrying the same request must not create a second booking.
6. An admin report: revenue per event, sell-through %, top customers (uses CTEs/window functions).

**Non-functional**
1. Invariant: a seat has **at most one active** (held or confirmed) booking, enforced by the database.
2. 200 concurrent buyers competing for 50 seats results in **exactly 50** successful bookings and 0 oversells.
3. Availability query for an event with 50,000 seats returns in under 50 ms on your laptop (measured, with the plan documented).
4. All schema changes are migrations; the whole schema is reproducible from scratch with one command.
5. Least-privilege roles for migrations vs application.

### I.3 Architecture

```mermaid
flowchart LR
    CLI["CLI / optional FastAPI layer"] --> SVC["Booking service (Python)<br/>transactions, retries"]
    SVC --> POOL["psycopg_pool / SQLAlchemy engine"]
    POOL --> PG[("PostgreSQL 16<br/>constraints, partial unique index,<br/>row locks, indexes")]
    MIG["Alembic migrations<br/>(migrator role)"] --> PG
    JOB["Expiry job<br/>releases expired holds"] --> POOL
    TEST["pytest + threaded<br/>concurrency tests"] --> SVC
```

**Suggested core tables** (you design columns and constraints; this is the skeleton):
`venues`, `events`, `seats` (unique `(event_id, section, row_label, seat_number)`), `customers`, `bookings` (`seat_id`, `customer_id`, `status` in `held/confirmed/cancelled/expired`, `expires_at`, `idempotency_key UNIQUE`), `payments_or_refunds`.
**Key design idea to discover and justify:** a *partial unique index* on `bookings(seat_id) WHERE status IN ('held','confirmed')`: only active bookings compete; historical rows do not.

### I.4 Recommended technology stack
- PostgreSQL 16 (Docker), Python 3.11+, `psycopg[binary]` + `psycopg_pool` *or* SQLAlchemy 2.x, Alembic, `pytest`, Docker Compose, optional FastAPI, optional GitHub Actions to run tests against a PostgreSQL service container.

### I.5 Step-by-step implementation
1. **Model first.** Write the ER diagram (Mermaid) and a one-page "invariants" list *before* any SQL. For each invariant decide: which constraint enforces it?
2. **Environment.** Docker Compose with PostgreSQL; create `migrator` and `app_user` roles.
3. **Schema migrations.** Alembic migration 001 (tables + constraints), 002 (indexes). Include `CHECK`s, FKs, the partial unique index, and indexes for your real query patterns (don't forget FK columns).
4. **Seed data.** A script that generates 50 events and ≥ 50,000 seats for one event (needed to test performance).
5. **Booking service.**
   - `hold_seat(customer, seat, idempotency_key)`: insert a booking in a transaction; catch the unique violation → "seat taken"; catch idempotency-key conflict → return the original result.
   - `confirm(booking_id)`: only valid if `held` and not expired (single guarded `UPDATE ... WHERE status='held' AND expires_at > now()`; check rowcount).
   - `cancel(booking_id)`, `expire_holds()` using `UPDATE ... WHERE status='held' AND expires_at <= now()` in batches (and consider `FOR UPDATE SKIP LOCKED` if multiple workers run it).
6. **Availability query.** Seats with no active booking, using `NOT EXISTS`. Examine `EXPLAIN (ANALYZE, BUFFERS)`, then index until you meet the 50 ms target. Record before/after plans.
7. **Reports.** Revenue per event (joins + `SUM`), sell-through (`COUNT` + `FILTER`), top customers per event (window `RANK`).
8. **Retry logic.** Wrap transactions in a retry helper for deadlocks/serialization failures.
9. **Concurrency tests.** Spawn 200 threads, each with its own connection, attempting to hold seats among 50; assert exactly 50 active bookings and no duplicates. Repeat with duplicate idempotency keys.
10. **Hardening.** Restrict `app_user`, add statement/lock timeouts, document backup and restore (`pg_dump`/`pg_restore`) and **actually restore into a fresh database and verify counts**.
11. **Write-up.** README: ER diagram, design decisions and trade-offs (why this isolation level? why a partial unique index rather than application locking?), benchmark tables, known limitations.

### I.6 Testing requirements
- **Constraint tests:** every invariant has a test that tries to violate it and expects a database error.
- **Atomicity tests:** fault injection mid-transaction leaves no partial rows.
- **Concurrency tests:** step 9, run at least 20 times to expose flakiness.
- **Idempotency tests:** same key twice returns the same booking.
- **Migration tests:** fresh database → upgrade head works; downgrade/upgrade cycle for each migration.
- **Performance test:** availability query timing recorded with plan.

### I.7 Expected final output
A public GitHub repository with: `docker-compose.yml`, `migrations/`, `src/`, `tests/`, `scripts/seed.py`, `docs/ER.md` (Mermaid), `docs/DECISIONS.md`, `docs/PERFORMANCE.md` (before/after plans), `README.md` with one-command setup, and CI running the test suite.

### I.8 Evaluation criteria

| Area | Weight | Excellent looks like |
|---|---|---|
| Schema & integrity | 25% | Every invariant enforced by the DB; correct keys, types, FK indexes; justified denormalization (if any) |
| Concurrency correctness | 25% | Zero oversells across repeated stress runs; clear reasoning about isolation/locking choices |
| Performance engineering | 15% | Plans documented; indexes justified by measurements; target met |
| Migrations & operability | 10% | Reproducible, reversible, safe-change principles followed; restore rehearsed |
| Security | 10% | Least privilege, parameterized everywhere, no secrets in repo |
| Testing | 10% | Meaningful constraint/concurrency/idempotency tests, not just happy paths |
| Documentation & reasoning | 5% | A reader understands *why*, not just *what* |

Use `PROJECT` for guided implementation help and `EVALUATE` to have your solution critiqued.

---

## J. Interview Preparation

### J.1 Fifteen technical questions with answers

**1. What is the difference between a primary key, a unique key, and a foreign key?**
A *primary key* uniquely identifies each row; it is `UNIQUE` + `NOT NULL` and there is one per table (possibly composite). A *unique* constraint also forbids duplicates but a table can have many, and nullability depends on the engine (PostgreSQL allows multiple `NULL`s in a unique column because `NULL`s are not considered equal). A *foreign key* requires that a column's value exist in another table's key (or be `NULL`), maintaining referential integrity. Mention referential actions (`RESTRICT`, `CASCADE`, `SET NULL`).

**2. What is normalization? What is 3NF? When would you denormalize?**
Normalization stores each fact once to avoid update, insert, and delete anomalies. 1NF: atomic values, no repeating groups. 2NF: no partial dependency on part of a composite key. 3NF: no non-key attribute depends on another non-key attribute ("the key, the whole key, and nothing but the key"). Denormalize deliberately, *after measuring*, for read performance (cached totals, reporting tables, materialized views), and own the consistency cost.

**3. WHERE vs HAVING?**
`WHERE` filters rows before grouping and cannot reference aggregates; `HAVING` filters groups after aggregation. Prefer `WHERE` for anything that doesn't need an aggregate, because it reduces work earlier.

**4. INNER JOIN vs LEFT JOIN, and a common pitfall?**
`INNER` keeps only matching rows; `LEFT` keeps all left rows with `NULL`s for non-matches. Pitfall: a `WHERE` condition on a right-table column (other than `IS NULL`) discards the `NULL` rows and silently converts the left join to an inner join; put such conditions in `ON`.

**5. What is an index and how does a B-tree index work? What does it cost?**
A sorted auxiliary structure mapping column values to row locations. A B-tree is a balanced, wide, shallow tree of pages: lookups need O(log n) page reads (typically 3–4), and linked leaves support range scans and ordered output. Costs: extra storage, slower writes (each insert/update/delete must maintain every index), and more work for the planner/vacuum.

**6. Explain composite index column ordering.**
An index on `(a, b, c)` is sorted by `a`, then `b` within `a`, and so on, so it can *seek* on `a`, `a+b`, `a+b+c` (leftmost prefix) but not efficiently on `b` alone. Put equality-filtered columns first, then range or sort columns, and consider selectivity and the actual queries you run.

**7. When might the database ignore an index?**
Tiny tables; low-selectivity predicates (returning a large part of the table, where a sequential scan is cheaper); functions or casts on the indexed column (fix with an expression index); leading wildcard `LIKE '%x'`; type mismatches; stale statistics; or the index doesn't match the query's leading columns.

**8. How do you diagnose a slow query?**
Reproduce with realistic data; get the plan with `EXPLAIN (ANALYZE, BUFFERS)`; look for sequential scans on large tables, large estimated-vs-actual row mismatches (stale stats → `ANALYZE`), expensive sorts/spills, nested loops over large sets; consider missing/incorrect indexes, N+1 patterns, `OFFSET` pagination, and over-fetching columns. Change one thing at a time and re-measure.

**9. Explain ACID.**
Atomicity: all or nothing (undo/rollback). Consistency: transactions preserve declared constraints/invariants (partly your responsibility). Isolation: concurrent transactions don't expose partial work (degree set by isolation level). Durability: committed data survives crashes (WAL flushed before commit acknowledgement). Give the transfer example.

**10. List the isolation levels and anomalies they prevent.**
Read Uncommitted → Read Committed → Repeatable Read → Serializable; increasing protection against dirty reads, non-repeatable reads, phantoms, with Serializable equivalent to some serial order. Add that engines differ: PostgreSQL's Repeatable Read is snapshot isolation (prevents phantoms but allows write skew) and its default is Read Committed; MySQL/InnoDB defaults to Repeatable Read; Serializable in PostgreSQL requires retries.

**11. What is MVCC and why use it?**
Multi-Version Concurrency Control keeps multiple row versions so readers use a consistent snapshot while writers create new versions; readers don't block writers and vice versa, improving concurrency. Cost: dead versions need cleanup (`VACUUM`), storage bloat, long transactions delay cleanup.

**12. What is a lost update and how do you prevent it?**
Two transactions read the same value, compute from it, and write, so one write overwrites the other. Prevent with: an atomic expression (`SET x = x - 1`), row locks (`SELECT ... FOR UPDATE`), optimistic locking with a version column, or `SERIALIZABLE` with retry.

**13. What is a deadlock and how do you handle it?**
Two or more transactions each hold a lock the other needs. The database detects the cycle and aborts one victim. Prevent by locking in a consistent global order, keeping transactions short, and locking fewer rows; handle by catching the error and retrying the transaction.

**14. SQL vs NoSQL: how do you choose?**
Start from access patterns, consistency requirements, data shape, and scale. Relational suits structured, relationship-rich data with strong integrity (most business systems). Key-value for caching/sessions; document for nested, aggregate-shaped data read as a unit; wide-column for massive write throughput with predefined queries; graph for relationship traversal. Many production systems are polyglot, but each additional datastore adds operational burden, so default to PostgreSQL until measurements justify more.

**15. How do you prevent SQL injection?**
Parameterized queries/prepared statements for all values; allowlists for identifiers; least-privilege database accounts; ORM use with care around raw SQL; input validation as defence-in-depth; and not exposing detailed database errors to users.

### J.2 Five scenario-based questions

**S1. "Two customers buy the last item at the same time. What happens and how do you prevent a double sale?"**
Without protection, both read stock = 1, both succeed (lost update). Solution: make check-and-decrement a single atomic statement (`UPDATE ... SET stock = stock - 1 WHERE id = ? AND stock > 0`) and inspect the affected row count; back it with `CHECK (stock >= 0)`. For unique items (seats), use a unique constraint or partial unique index so the second insert fails. Mention idempotency keys for retries and handling the loser gracefully ("sold out").

**S2. "A query is fast in development and slow in production."**
Different data volume and distribution; development tables are tiny so full scans are cheap. Check production plan with `EXPLAIN (ANALYZE, BUFFERS)`, statistics freshness, missing indexes, cache effects, lock contention, and concurrent load. Reproduce with a production-sized copy (anonymized). Fix with indexes or query rewrite, verify, and add monitoring so you see the regression next time.

**S3. "Under load, the app throws 'too many connections'."**
Likely each request/worker opens its own connection, or connections leak. Fix: use a bounded pool in each app instance, ensure connections are always released, set sensible pool size × instance count below the DB's limit, shorten transactions, add a pooler such as PgBouncer if many instances exist, and set pool timeouts so overload degrades gracefully. Investigate "idle in transaction" sessions as a leak signal.

**S4. "Design a schema for a multi-tenant SaaS app."**
Options: separate database per tenant (strong isolation, high operational cost), schema per tenant (middle), or shared tables with a `tenant_id` column (cheapest, needs discipline). For shared tables: `tenant_id` on every tenant-owned table, composite indexes and unique constraints that include `tenant_id`, composite foreign keys where appropriate, and PostgreSQL Row-Level Security so a missing `WHERE` cannot leak data. Discuss noisy neighbours, per-tenant backup/restore needs, and compliance requirements to justify the choice.

**S5. "How do you add a NOT NULL column to a 500M-row table without downtime?"**
Expand/contract: add nullable column (fast), deploy code writing it, backfill in small batches, add a `CHECK (col IS NOT NULL) NOT VALID` then `VALIDATE CONSTRAINT` (lighter locking in PostgreSQL), and only then set `NOT NULL`; use `lock_timeout`, and test the migration on production-sized data first.

### J.3 Common interview mistakes
- Reciting definitions without a concrete example (always give one: "like transferring money…").
- Saying "just add an index" without discussing the plan, write cost, or column order.
- Claiming one database/isolation level behaves identically everywhere (engines differ; say which you mean).
- Treating the ORM as magic and being unable to describe the SQL it generates.
- Equating "ACID" with "my app is correct," or "CAP" with "pick any two."
- Ignoring failure modes: crashes, retries, concurrent writers, replica lag.
- Not asking clarifying questions in design scenarios (read/write ratio, scale, consistency needs).
- Over-engineering (sharding, microservices, five databases) for modest requirements.

### J.4 Important terminology

| Term | One-line meaning |
|---|---|
| RDBMS | Relational database management system |
| Schema | Definition of tables, columns, types, constraints |
| Primary / foreign / unique key | Identity / reference / no-duplicates rules |
| Normalization / denormalization | Removing / deliberately adding redundancy |
| Index (B-tree) | Sorted structure for fast lookup and range scans |
| Selectivity | Fraction of rows a predicate matches (low fraction = highly selective) |
| Query plan / planner | Chosen execution strategy / the component that chooses |
| Sequential scan | Read the whole table |
| Covering index | Index containing every column a query needs |
| Transaction / ACID | Unit of work / its four guarantees |
| WAL | Write-ahead log: durable record of changes before data pages are written |
| Isolation level | How much concurrent transactions can observe of each other |
| MVCC | Multiple row versions for non-blocking reads |
| Dirty/non-repeatable/phantom read, lost update, write skew | Concurrency anomalies |
| Pessimistic / optimistic locking | Lock first / detect conflict at write time |
| Deadlock | Cyclic lock waiting |
| Idempotency | Repeating an operation has the same effect as doing it once |
| Migration | Versioned schema change script |
| Connection pool | Reusable set of open connections |
| N+1 | One query for a list plus one query per item |
| OLTP / OLAP | Transactional / analytical workloads |
| Replication lag | Delay before a replica reflects primary's changes |
| PITR | Point-in-time recovery using base backup + WAL |
| SQL injection | Attacker input interpreted as SQL |

---

## K. Knowledge Assessment

Attempt without notes. Write answers down *before* checking the key at the very end of this section. If you score below ~80%, use `REVIEW` before moving on.

### K.1 Multiple choice (10 questions; 1 point each)

**Q1.** Which statement about `NULL` in SQL is correct?
A. `NULL = NULL` evaluates to true
B. `NULL` represents an unknown value, and comparing it with `=` yields unknown
C. `COUNT(column)` counts rows where the column is `NULL`
D. `NULL` is equivalent to an empty string

**Q2.** Which mechanism guarantees that an `orders.customer_id` can only contain IDs of existing customers?
A. `CHECK` constraint on `orders`
B. A unique index on `customers.id`
C. A foreign key constraint
D. Validating in the Python service layer

**Q3.** With a B-tree index on `(a, b, c)`, which query can use it most effectively to *seek*?
A. `WHERE c = 1`
B. `WHERE b = 1`
C. `WHERE a = 1 AND b = 2`
D. `WHERE b = 2 AND c = 3`

**Q4.** What is PostgreSQL's default transaction isolation level?
A. Read Uncommitted
B. Read Committed
C. Repeatable Read
D. Serializable

**Q5.** Which mechanism primarily provides **durability**?
A. Foreign keys
B. Writing the change to the write-ahead log and flushing it before acknowledging commit
C. Connection pooling
D. Index maintenance

**Q6.** Why does `WHERE lower(email) = 'a@x.com'` typically *not* use a plain index on `email`?
A. Indexes only work on numeric columns
B. The index stores the raw values, not `lower(value)`, so the function must be applied to every row unless an expression index exists
C. `lower` is not allowed in `WHERE`
D. Indexes are used only with `ORDER BY`

**Q7.** Which technique prevents SQL injection through *values*?
A. Escaping quotes manually with `replace("'", "''")`
B. Parameterized queries with bound parameters
C. Using uppercase SQL keywords
D. Hiding table names

**Q8.** Two transactions each read that at least one doctor is on call, then each marks a *different* doctor as off call; now nobody is on call. This anomaly is:
A. Dirty read
B. Phantom read only
C. Write skew
D. Deadlock

**Q9.** Which is the best choice for storing currency amounts in a relational database?
A. `FLOAT`
B. `TEXT`
C. Integer minor units (cents) or `NUMERIC`
D. `REAL` with rounding in the UI

**Q10.** What is the main benefit of MVCC?
A. It removes the need for transactions
B. Readers and writers generally don't block each other because readers use snapshots of older row versions
C. It eliminates all concurrency anomalies at every isolation level
D. It makes indexes unnecessary

### K.2 Short answer (5 questions; 2 points each)

**SA1.** Explain the difference between `WHERE` and `HAVING`, using a one-sentence example.
**SA2.** Why is "check if the email exists, then insert" in application code unsafe, and what is the correct fix?
**SA3.** What is a *covering index*, and what is its cost?
**SA4.** Describe how a deadlock occurs between two transactions and give two ways to reduce deadlocks.
**SA5.** Why do engineers use the expand/contract pattern for schema changes in production?

### K.3 Practical problem solving (3 questions; 5 points each)

**P1.** Using the shop schema (`customers`, `orders`, `order_items`), write a query returning, for **every** customer (including those with no orders): name, number of orders, and total spent in cents (0 if none), sorted by total spent descending.

**P2.** This PostgreSQL query is slow on a table with 5 million rows. The plan shows a sequential scan with "Rows Removed by Filter: 4,999,000" and a separate sort.
```sql
SELECT * FROM tickets
WHERE assignee_id = 7 AND status = 'open'
ORDER BY created_at DESC
LIMIT 20;
```
Propose an index (or indexes), justify the column order, and state what you would expect to see in the new plan.

**P3.** Find the concurrency bug and fix it in **two different ways**:
```python
def withdraw(conn, account_id, amount):
    balance = conn.execute("SELECT balance_cents FROM accounts WHERE id = %s", (account_id,)).fetchone()[0]
    if balance >= amount:
        conn.execute("UPDATE accounts SET balance_cents = %s WHERE id = %s",
                     (balance - amount, account_id))
        conn.commit()
        return True
    return False
```

---

### ⚠️ ANSWER KEY (do not read until you have attempted everything above)

**Multiple choice:** Q1 **B** · Q2 **C** · Q3 **C** · Q4 **B** · Q5 **B** · Q6 **B** · Q7 **B** · Q8 **C** · Q9 **C** · Q10 **B**

Brief reasoning: Q1: three-valued logic; `COUNT(col)` skips NULLs. Q2: only an FK enforces existence (a `CHECK` can't query other tables; app validation is racy). Q3: leftmost prefix `a, b`. Q4: PostgreSQL's default is Read Committed. Q5: WAL flush on commit. Q6: expression index needed. Q7: manual escaping is error-prone and fragile; parameters separate code from data. Q8: write skew (different rows written, shared invariant broken). Q9: avoid binary floating point. Q10: snapshots mean non-blocking reads; MVCC does *not* remove all anomalies.

**Short answers (key points to hit):**
- **SA1:** `WHERE` filters rows before grouping; `HAVING` filters groups after aggregation. Example: `SELECT customer_id, SUM(total) FROM orders WHERE status <> 'cancelled' GROUP BY customer_id HAVING SUM(total) > 1000;`.
- **SA2:** Race condition: two concurrent requests can both see "no such email" and both insert. Fix: `UNIQUE` constraint on email (ideally case-normalized, e.g., a unique index on `lower(email)`) and catch the unique-violation error to show a friendly message.
- **SA3:** An index that contains all columns a query needs, enabling an index-only scan without touching the table (`INCLUDE` in PostgreSQL). Cost: larger index, more write overhead, and the need for visibility-map/vacuum health to realize index-only benefits in PostgreSQL.
- **SA4:** T1 locks A then requests B, T2 locks B then requests A, so each waits forever; the DB detects the cycle and aborts one. Reduce: lock resources in a consistent order, keep transactions short, touch fewer rows, retry on deadlock errors.
- **SA5:** Application and database deploy separately and old and new code run simultaneously during rollouts; making additive changes first, migrating data in batches, switching, and only then removing old structures keeps every intermediate state compatible and allows rollback without downtime or long locks.

**Practical:**
- **P1.**
```sql
SELECT c.name,
       COUNT(DISTINCT o.id) AS order_count,
       COALESCE(SUM(oi.qty * oi.unit_price_cents), 0) AS spent_cents
FROM customers c
LEFT JOIN orders o       ON o.customer_id = c.id
LEFT JOIN order_items oi ON oi.order_id = o.id
GROUP BY c.id, c.name
ORDER BY spent_cents DESC;
```
`COUNT(DISTINCT o.id)` is needed because joining items multiplies order rows. `COALESCE` converts the `NULL` sum for customers without orders to 0. (Cancelled orders can be excluded by adding `AND o.status <> 'cancelled'` to the first `ON` clause.)
- **P2.** Best general answer: `CREATE INDEX CONCURRENTLY idx_tickets_assignee_status_created ON tickets (assignee_id, status, created_at DESC);` Equality-filtered columns first (`assignee_id`, `status`), then the sort column so rows come out already ordered and `LIMIT 20` can stop early. Expect an `Index Scan` on that index, no separate `Sort`, and execution reading a few dozen rows. A strong alternative if "open" tickets are a small fraction: a *partial* index `(assignee_id, created_at DESC) WHERE status = 'open'`, which is smaller and faster to maintain but serves only that status. Run `ANALYZE` and re-check estimated vs actual rows. Also note `SELECT *` could be narrowed to needed columns.
- **P3.** Bug: read-modify-write race (lost update); two concurrent withdrawals both read the same balance and the later write overwrites the earlier one (and the balance check can pass for both → overdraw). Fix 1 (atomic statement): `UPDATE accounts SET balance_cents = balance_cents - %s WHERE id = %s AND balance_cents >= %s` and return `rowcount == 1`. Fix 2 (pessimistic lock): within one transaction, `SELECT balance_cents ... FOR UPDATE`, then check and update. Other acceptable fixes: optimistic version column, or `SERIALIZABLE` isolation with retry. Plus a `CHECK (balance_cents >= 0)` as backstop and `conn.rollback()` on the failure path.

**Scoring:** MCQ /10, short /10, practical /15 = 35. ≥ 28 is ready to proceed; 20–27 do `REVIEW` on the missed areas; < 20 revisit Sections B and D.

---

## L. Learning Resources

> I cannot browse the web from this environment, so URLs below are ones I know to be long-standing, official or widely used. If any link has moved, search the resource's title. Anything that costs money is marked **(paid)**.

### Official documentation
- PostgreSQL documentation: https://www.postgresql.org/docs/ (read: *Tutorial*, *SQL Language*, *Concurrency Control*, *Performance Tips*, *Backup and Restore*)
- SQLite documentation: https://www.sqlite.org/docs.html (see *Query Planner*, *Atomic Commit*, *STRICT tables*, *Window Functions*)
- Python `sqlite3` module: https://docs.python.org/3/library/sqlite3.html
- SQLAlchemy 2.x documentation (start with the *Unified Tutorial*): https://docs.sqlalchemy.org/
- Alembic: https://alembic.sqlalchemy.org/
- psycopg 3: https://www.psycopg.org/psycopg3/docs/
- Docker `postgres` image: https://hub.docker.com/_/postgres

### Free interactive practice / labs
- SQLBolt (interactive SQL lessons): https://sqlbolt.com/
- PostgreSQL Exercises: https://pgexercises.com/
- SQLZoo: https://sqlzoo.net/
- Select Star SQL: https://selectstarsql.com/
- SQL Murder Mystery (Knight Lab): https://mystery.knightlab.com/
- Mode SQL Tutorial: https://mode.com/sql-tutorial/
- Query plan visualizers: https://explain.dalibo.com/ and https://explain.depesz.com/ (paste PostgreSQL plans)

### Free courses and video
- **CMU 15-445/645 "Intro to Database Systems" (Andy Pavlo)**: lectures free on YouTube; course site https://15445.courses.cs.cmu.edu/ . University-level; excellent for internals (storage, indexes, concurrency control). Start after finishing the basics here.
- freeCodeCamp's YouTube channel hosts several full-length SQL and PostgreSQL courses (search "freeCodeCamp SQL" / "PostgreSQL"); quality varies by video, so cross-check against official docs.

### Reading (free)
- *Use The Index, Luke!* by Markus Winand (free online): https://use-the-index-luke.com/ : the best practical guide to indexes and SQL performance.
- *The Internals of PostgreSQL* (Hironobu Suzuki, free online): https://www.interdb.jp/pg/
- *Readings in Database Systems* ("Red Book"): http://www.redbook.io/
- Jepsen: consistency models and database analyses: https://jepsen.io/consistency and https://jepsen.io/analyses
- OWASP SQL Injection Prevention Cheat Sheet: https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html
- PostgreSQL wiki, "Don't Do This": https://wiki.postgresql.org/wiki/Don%27t_Do_This
- Paper: *A Critique of ANSI SQL Isolation Levels* (Berenson et al., 1995): searchable; freely available from Microsoft Research.

### Books **(paid)**: optional, high value
- *Designing Data-Intensive Applications*, Martin Kleppmann (O'Reilly). The single best book for this entire curriculum (relevant again in Topics 07, 08, 12). Check your university library for access.
- *Database Internals*, Alex Petrov (O'Reilly).
- *SQL Performance Explained*, Markus Winand (the *Use The Index, Luke* content in book form).

### GitHub repositories
- PostgreSQL source (read-only mirror): https://github.com/postgres/postgres
- SQLAlchemy: https://github.com/sqlalchemy/sqlalchemy
- pgvector (vector search in PostgreSQL): https://github.com/pgvector/pgvector
- Awesome Postgres (curated list): https://github.com/dhamaniasad/awesome-postgres

---

## M. Completion Checklist

Mark an item only when you can do it **from a blank file, without AI assistance**. "I followed a tutorial" is not the same as "I can do it."

### Theoretical understanding
- [ ] I can explain, with an example, why the relational model separates logical structure from physical storage.
- [ ] I can define PK, FK, UNIQUE, NOT NULL, CHECK and explain what bug each prevents.
- [ ] I can normalize a table to 3NF and explain each anomaly it removes.
- [ ] I can explain how a B-tree index works and list its costs.
- [ ] I can explain leftmost-prefix and at least four reasons an index might not be used.
- [ ] I can explain each ACID property and how WAL provides durability.
- [ ] I can name the isolation levels, the anomalies each prevents, and how PostgreSQL's behaviour differs from the SQL standard's table.
- [ ] I can explain MVCC and why `VACUUM` exists.
- [ ] I can explain optimistic vs pessimistic locking and when to choose each.
- [ ] I can explain why connections are pooled and what goes wrong without a pool.
- [ ] I can compare relational, key-value, document, and wide-column stores in terms of trade-offs.

### Practical implementation
- [ ] I created a multi-table schema with all appropriate constraints and proved each rejects bad data.
- [ ] I wrote joins, aggregations with `HAVING`, a CTE, and a window function from scratch.
- [ ] I measured an index's effect with `EXPLAIN` and timing, and found a case where an index wasn't used.
- [ ] I implemented an all-or-nothing multi-step operation and tested rollback with fault injection.
- [ ] I prevented a lost update in at least two different ways.
- [ ] I wrote parameterized queries everywhere and demonstrated an injection attack against a vulnerable version.
- [ ] I wrote and ran versioned migrations, including a data backfill.
- [ ] I set up PostgreSQL locally (Docker) and used `psql` comfortably.
- [ ] I used SQLAlchemy and inspected the SQL it generated; I fixed an N+1.
- [ ] I created least-privilege database roles.
- [ ] I performed a backup **and restored it** into a fresh database.

### Independent problem-solving
- [ ] Given a slow query, I can diagnose it from the plan and fix it without hints.
- [ ] Given a new domain, I can design a schema, list its invariants, and map each invariant to a constraint.
- [ ] I can reproduce a concurrency bug (lost update, write skew, deadlock) deliberately and fix it.
- [ ] I can plan a zero-downtime schema change for a large table.
- [ ] I completed the TicketRush project; the concurrency test passes repeatedly with zero oversells.
- [ ] I scored ≥ 80% on the Knowledge Assessment on my first attempt (or reviewed and retook it).

### Interview readiness
- [ ] I can answer all 15 technical questions aloud, with examples, in under two minutes each.
- [ ] I can walk through all 5 scenario questions, asking clarifying questions first.
- [ ] I can whiteboard an ER diagram and the SQL for a 4–5 table domain.
- [ ] I can explain the trade-offs behind every design decision in my project.
- [ ] I can state where PostgreSQL, MySQL, and SQLite behave differently on at least three points.

> **Gate to Topic 02:** when you believe every box is genuinely checked, tell me explicitly (for example: "Topic 01 is complete"). Only then will I mark it complete in `LEARNING_PROGRESS.md`; say `NEXT TOPIC` to proceed. If some boxes are unchecked, use `REVIEW`, `PRACTICE`, or `QUIZ` first.

---

### Appendix: Suggested 4-week study plan

| Week | Focus | Output |
|---|---|---|
| 1 | Sections B.1–B.7, Examples 1–3, beginner exercises | Shop schema, query set, injection demo |
| 2 | B.8–B.9, Examples 4–6, intermediate I1–I3 | Index experiment report, normalization exercise |
| 3 | B.10–B.13, Examples 7–9, intermediate I4–I5, advanced A1–A2 (PostgreSQL in Docker) | Concurrency transcripts, deadlock fix |
| 4 | Sections E–G, project TicketRush, A3, assessment, interview practice | GitHub repo, assessment score |
