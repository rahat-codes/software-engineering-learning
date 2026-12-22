# 30-Day Roadmap: from foundations to a deployed, portfolio-ready application

**Goal:** become able to build, secure, test, deploy, and maintain a real application, using LLMs wisely (the Forward Deployed Engineer path).
**Time:** 8–10 hours/day. **Days 1–25:** the 13 topics in fixed order. **Days 26–30:** integrated capstone.

## 0. Honest expectations

- One month gives you **working fluency in the essential 20%**, not mastery. You will finish able to build and ship a complete small application and to reason about its security and reliability. Deep specialization comes after.
- Each topic gets **ESSENTIAL** depth; **USEFUL** items are recognized; **ADVANCED** items are one paragraph of awareness.
- **Slip rule:** if you fall more than a day behind, cut USEFUL items first, then shorten exercises. **Never cut:** security basics (Days 4–11), the restore drill (Day 24), and the tests (Days 19–20).
- 10 hours/day for 30 days is demanding. Sleep, a daily walk, and one genuinely lighter evening per week are part of the plan, not a luxury. If you are exhausted, retention drops and AI-dependence rises.

## 1. Daily rhythm (adjust to 8 h by trimming independent building)

| Time | Activity | Purpose |
|---|---|---|
| 2 h | Instructor-led concept lesson (with STOP questions) | Understand *why* |
| 2 h | Guided implementation (run, modify, break the lesson code) | Understand *how* |
| 2–3 h | Independent application development (StudyHub) | Build real skill |
| 1 h | AI-assisted engineering practice (prompt → review → test → fix) | Use LLMs responsibly |
| 1 h | Revision + knowledge check (explain it in your own words) | Make it stick |
| ~1 h | Breaks, meals (spread through the day) | Stay sharp |

Checkpoint days (7, 14, 21): the revision block grows to 2 h, independent building shrinks to 1–2 h.

## 2. What each topic expects (priority labels)

| Topic | ESSENTIAL | USEFUL | ADVANCED (awareness) |
|---|---|---|---|
| 1 Databases | tables, keys, CRUD, joins, constraints, transactions, injection-safe Python | indexes + EXPLAIN, junction tables, normalization idea | MVCC, WAL, isolation anomalies, planner |
| 2 Encryption | hashing vs encryption vs encoding; HTTPS/TLS idea; symmetric vs asymmetric idea | encrypting a field with a library | key exchange math, cipher modes |
| 3 AuthN/AuthZ | password hashing, sessions/tokens, ownership & role checks | JWT details, OAuth login idea | OAuth/OIDC flows in depth, SSO |
| 4 Secrets | env vars, `.env` + `.gitignore`, never commit secrets, rotation | secret scanners, secret managers | KMS/HSM, Vault |
| 5 App security | OWASP Top 10 overview; injection, XSS, CSRF, broken access control; validation | rate limiting, security headers, dependency scanning | threat modelling frameworks, pen-testing |
| 6 Request & server | HTTP, REST, status codes, routing, validation, errors, middleware | CORS, pagination, API docs | async internals, WebSockets |
| 7 System design | requirements → components → diagram; trade-offs | API design, ADRs (decision records) | distributed-systems theory |
| 8 Scalability | stateless servers, caching idea, DB bottleneck, queues idea | horizontal vs vertical scaling | sharding, consensus |
| 9 Load testing | run a load test, read latency/error rate, find a bottleneck | percentiles, test design | capacity planning models |
| 10 Testing | pytest, unit + API tests, test database, reviewing AI-written tests | mocking, coverage | property-based/fuzz testing |
| 11 Deployment & DevOps | Git workflow, Docker basics, env config, deploy to a free host, simple CI | Docker Compose, release/rollback | Kubernetes, IaC |
| 12 Disaster recovery | backups, **restore drill**, RPO/RTO meaning | backup schedule, failure scenarios | multi-region, PITR |
| 13 Monitoring | structured logs, health check, key metrics, simple alerts | dashboards, error tracking | tracing, SLO math |

## 3. The one evolving application: **StudyHub**

A university productivity platform: users, projects, tasks, comments, optional AI summary of a project's tasks.

| Topic | What StudyHub gains |
|---|---|
| 1 Databases | schema + data-access layer (users, projects, members, tasks) |
| 2 Encryption | HTTPS understanding; one encrypted sensitive field |
| 3 AuthN/AuthZ | registration, login, protected routes, "only project members can see tasks" |
| 4 Secrets | config via environment; no keys in Git |
| 5 App security | injection/XSS/CSRF review, validation, rate limiting |
| 6 Request & server | clean REST API with validation and error handling |
| 7 System design | architecture diagram + decision records |
| 8 Scalability | caching idea, stateless design review |
| 9 Load testing | measured limits and one fixed bottleneck |
| 10 Testing | automated test suite |
| 11 Deployment | Docker image, CI, public URL |
| 12 Disaster recovery | backup + proven restore |
| 13 Monitoring | logs, health check, alert |

## 4. Day-by-day schedule

| Day | Topic | Learning objective (what you can do by tonight) | Build / practical | Revision & assessment | Milestone |
|---|---|---|---|---|---|
| 1 | 1 Databases, Part 1 | Explain tables/keys; write CRUD | Tasks table + CRUD in Python | STOP 1, K1–K2 | |
| 2 | 1 Databases, Part 2 | Model relationships; use constraints and joins | StudyHub schema v1 | STOP 2, K3–K5 | |
| 3 | 1 Databases, Part 3 | Use transactions, indexes (concept), safe Python access | `db.py` + tests (Section J) | STOP 3, K6–K8, Topic 1 assessment | **M1:** data layer |
| 4 | 2 Encryption, Part 1 | Distinguish hashing / encryption / encoding; explain HTTPS | Python demos of each (`hashlib`, `base64`) | Explain-it-back quiz | |
| 5 | 2 Encryption, Part 2 | Encrypt/decrypt a field; understand certificates conceptually | Encrypt one StudyHub field safely | Topic 2 assessment | |
| 6 | 3 AuthN, Part 1 | Why passwords are hashed; registration flow | "Just enough" FastAPI crash course (USEFUL, 1 h); registration endpoint with password hashing | STOP questions | |
| 7 | 3 AuthN, Part 2 | Login with sessions or tokens | Login endpoint + protected route | **Checkpoint:** 2 h review of Days 1–6 | |
| 8 | 3 AuthZ | Authentication ≠ authorization; ownership & role checks | "Only members see this project" rule + tests | Topic 3 assessment | **M2:** secure registration/login + protected API |
| 9 | 4 Secrets | Keep secrets out of code and Git | Move config to env vars; `.gitignore`; scan repo for leaks | Topic 4 assessment | |
| 10 | 5 App security, Part 1 | Recognize OWASP Top 10; injection, XSS | Attack your own app (injection, XSS) and fix | STOP questions | |
| 11 | 5 App security, Part 2 | CSRF, access-control bugs, validation, rate limiting | Security review of StudyHub, with AI review + manual review | Topic 5 assessment | **M3:** hardened StudyHub |
| 12 | 6 Request & server, Part 1 | HTTP, REST, status codes, routing | Clean CRUD API for projects/tasks | STOP questions | |
| 13 | 6 Request & server, Part 2 | Validation, errors, middleware, logging basics | Error handling + request validation + OpenAPI docs | STOP questions | |
| 14 | 6 Request & server, Part 3 | Connect a simple frontend; pagination | Minimal UI calling the API | **Checkpoint:** 2 h review of Days 7–13; Topic 6 assessment | **M4:** complete REST API |
| 15 | 7 System design, Part 1 | Turn requirements into components | Requirements doc + architecture diagram for StudyHub v2 | STOP questions | |
| 16 | 7 System design, Part 2 | Compare options; write a decision record | 2 ADRs (e.g., SQLite vs PostgreSQL; sessions vs tokens) | Topic 7 assessment | |
| 17 | 8 Scalability | Stateless servers, caching idea, DB bottleneck | Add a simple cache to one slow endpoint; document limits | Topic 8 assessment | |
| 18 | 9 Load testing | Run a load test; read latency and error rate | Load-test StudyHub, find and fix one bottleneck | Topic 9 assessment | |
| 19 | 10 Testing, Part 1 | Unit tests, fixtures, test databases | pytest suite for the data layer | STOP questions | |
| 20 | 10 Testing, Part 2 | API tests; review AI-written tests critically | API tests incl. auth and permission cases | Topic 10 assessment | **M5:** automated tests |
| 21 | 11 Deployment, Part 1 | Git workflow; Docker basics | Dockerize StudyHub | **Checkpoint:** 2 h review of Days 14–20 | |
| 22 | 11 Deployment, Part 2 | Deploy with env config to a free-tier host (verify current free terms first) | Public deployment | STOP questions | |
| 23 | 11 DevOps | Simple CI pipeline; rollback idea | GitHub Actions running tests on each push | Topic 11 assessment | **M6:** deployed app |
| 24 | 12 Disaster recovery | Backups; define RPO/RTO; **restore** | Backup script + restore drill into a fresh database | Topic 12 assessment | |
| 25 | 13 Monitoring | Logs, health checks, metrics, alerts | Structured logs, `/health`, one alert | Topic 13 assessment | **M7:** production-ready StudyHub |
| 26 | Capstone 1 | Discovery and design | Capstone requirements, user stories, architecture, schema (written *before* coding) | Design review with me | |
| 27 | Capstone 2 | Data + API | Database, core endpoints, tests | Daily review | |
| 28 | Capstone 3 | Security + AI feature | Auth, permissions, secrets; one LLM API feature with safe key handling and failure handling | Security checklist | |
| 29 | Capstone 4 | Verify and ship | Test suite, load test, deploy, monitoring | Troubleshooting drill (I will help you break something) | |
| 30 | Capstone 5 | Document and present | README, ADRs, restore drill, 5-minute demo, retrospective | Final self-assessment vs. FDE skill list | **Portfolio capstone** |

## 5. Capstone (Days 26–30)

**Scenario (pick one, or bring a real small client such as a club or small business):** *a booking / request-tracking / workflow platform for a small organization*, including one practical LLM feature (for example, summarizing or classifying incoming requests).

**It must demonstrate:** requirements → architecture; relational database; REST API; third-party/LLM API integration; authentication + authorization; secrets handled correctly; security review; automated tests; load test numbers; deployed with CI; backup and restore proof; logging + health check; written technical decisions; a clear explanation for a *non-technical* stakeholder.

## 6. How assessment works

- Each topic ends with a **knowledge check** (reasoning questions, answered to me) and a **practical deliverable**.
- A topic is marked complete **only** when you have (1) completed the deliverable, (2) explained the key ideas in your own words, and (3) fixed the gaps I point out.
- Weekly checkpoints (Days 7, 14, 21) include a mixed review quiz and re-explaining earlier topics.

## 7. Commands

`START` · `CONTINUE` · `EXPLAIN [concept]` · `PRACTICE` · `QUIZ` · `HINT` · `PROJECT` · `EVALUATE` · `REVIEW` · `PROGRESS` · `NEXT TOPIC` · `DEEP DIVE [concept]`
