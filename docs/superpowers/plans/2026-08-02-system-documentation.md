# AutoVOC System Documentation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce a verified field-level database dictionary, a complete functional overview, a system documentation index, and an accurate root README for the current AutoVOC project.

**Architecture:** Treat PostgreSQL metadata, SQL definitions, backend code, frontend routes, and tests as evidence sources. Write curated Markdown for business meaning, then enforce structural coverage with lightweight tests that compare documentation against code-defined tables and frontend routes.

**Tech Stack:** Markdown, PostgreSQL `information_schema`/catalog queries, Python/pytest, ripgrep, FastAPI, Next.js, LangGraph.

## Global Constraints

- Work only on branch `codex/system-documentation`.
- Do not modify application behavior, database structure, prompts, APIs, or frontend pages.
- Do not include passwords, API keys, tokens, or other sensitive values.
- Do not record live row counts.
- Mark meanings not confirmed by code as “代码未明确说明”.
- Use stable IDs: `DB-*`, `FN-*`, and `AI-*`.
- Keep all user-facing documents in UTF-8 Markdown under `docs/system/`.

---

### Task 1: Documentation coverage contract

**Files:**
- Create: `tests/test_system_documentation.py`
- Create: `docs/system/README.md`

**Interfaces:**
- Consumes: table names parsed from `schema/data_access_schema.sql` and runtime `CREATE TABLE` blocks; page routes discovered below `frontend/src/app`.
- Produces: tests that require every discovered table and every business page route to appear in the corresponding system document.

- [ ] **Step 1: Write failing tests**

Create tests that:

1. Assert `docs/system/database-dictionary.md` and `docs/system/functional-overview.md` exist.
2. Extract `data_asset.<table>` from every `CREATE TABLE` statement in `schema/**/*.sql` and `app/**/*.py`; assert each exact table name occurs in `database-dictionary.md`.
3. Convert every `frontend/src/app/**/page.tsx` path into its route; exclude `/` only as a duplicate redirect entry, and assert every remaining route occurs in `functional-overview.md`.
4. Assert `docs/system/README.md` links both documents.
5. Assert root `README.md` does not contain `不包含旧前端和旧后端`.
6. Scan the four delivered Markdown files for common credential patterns and reject plaintext `postgresql://...:...@`, `sk-...`, or `api_key=<value>`.

- [ ] **Step 2: Run tests and verify RED**

Run: `$env:PYTHONPATH='.'; pytest tests/test_system_documentation.py -q`

Expected: FAIL because the two main documents do not exist and the README remains stale.

- [ ] **Step 3: Add the system documentation index**

Create `docs/system/README.md` with:

- document purpose and intended readers;
- links to `database-dictionary.md` and `functional-overview.md`;
- quick index for database layers `DB-ODS` through `DB-LINEAGE`;
- quick index for function groups `FN-HOME` through `FN-SYSTEM` and AI capabilities `AI-DATA`, `AI-QA`, `AI-REPORT`, `AI-INSIGHT`;
- an explicit note that business, function, and data flow diagrams are a later deliverable and no empty placeholder files exist.

- [ ] **Step 4: Commit the coverage contract**

```bash
git add tests/test_system_documentation.py docs/system/README.md
git commit -m "test: define system documentation coverage"
```

### Task 2: Field-level database dictionary

**Files:**
- Create: `docs/system/database-dictionary.md`
- Test: `tests/test_system_documentation.py`

**Interfaces:**
- Consumes: `schema/data_access_schema.sql`, runtime table SQL in `app/services` and `app/agents`, PostgreSQL catalog metadata, services and Agent tools that read/write tables.
- Produces: complete database dictionary referenced by later flow diagrams.

- [ ] **Step 1: Capture read-only database evidence**

Query PostgreSQL without printing credentials:

- schemas and tables;
- columns, types, nullability, defaults and ordinal positions;
- primary keys, unique constraints and foreign keys;
- indexes.

Save no credential-bearing dump. Compare the actual table set with code-defined `CREATE TABLE` statements and record only structural differences in the document.

- [ ] **Step 2: Write the database overview and table inventory**

Create sections:

- `DB-OVERVIEW` connection/config behavior without a password;
- `DB-ODS`, `DB-DWD`, `DB-REL`, `DB-ADS`;
- `DB-TASK`, `DB-COMPETITOR`, `DB-PROFILE`, `DB-AI`, `DB-SYSTEM`, `DB-LINEAGE`;
- one inventory table listing exact table name, Chinese name, layer, producer and main consumer.

- [ ] **Step 3: Write every field dictionary**

For each discovered table, include:

- purpose, producer/update timing, consumers, keys/indexes, upstream/downstream;
- a field table with `字段名 | 类型 | 可空 | 默认值 | 中文含义 | 生产方式 | 来源或口径`;
- one of the approved production types: 原始录入、ETL 标准化、直接统计、规则计算、LLM 标签、LLM 总结、系统配置.

Use SQL comments and code behavior for meanings. When no evidence exists, write “代码未明确说明”.

- [ ] **Step 4: Document relationships and differences**

Add:

- event/content/comment/author relationship chain;
- report cache and report asset relationship;
- competitor account/work/insight/report relationship;
- comment-user profile raw/result/score relationship;
- lineage node/edge relationship;
- actual-database versus code-defined differences, including tables found on only one side.

- [ ] **Step 5: Run coverage tests and commit**

Run: `$env:PYTHONPATH='.'; pytest tests/test_system_documentation.py -q`

Expected: database table coverage passes; functional overview and root README checks may remain failing until later tasks.

```bash
git add docs/system/database-dictionary.md tests/test_system_documentation.py
git commit -m "docs: add database table dictionary"
```

### Task 3: Complete functional overview

**Files:**
- Create: `docs/system/functional-overview.md`
- Test: `tests/test_system_documentation.py`

**Interfaces:**
- Consumes: Next.js page routes and navigation, FastAPI routes, services, four LangGraph agents and their tools, asset/report persistence code.
- Produces: function reference used by later business and function flow diagrams.

- [ ] **Step 1: Inventory current functions from code**

Cross-check:

- every `frontend/src/app/**/page.tsx` route;
- primary and secondary navigation entries;
- FastAPI endpoints in `app/routers/tasks.py`;
- Agent capabilities registered in `app/agents/core/dispatcher.py`;
- graph nodes, tools, time rules and storage for data question, QA, report, insight and competitor report packages.

- [ ] **Step 2: Write product and architecture sections**

Add:

- `FN-OVERVIEW` product positioning, users and boundaries;
- frontend, FastAPI, service, Agent, ETL and PostgreSQL responsibilities;
- route-to-page matrix covering every discovered page route;
- overall input → processing → presentation → asset persistence chain.

- [ ] **Step 3: Write business module sections**

Use the fixed function template for:

- `FN-HOME` AutoVOC home and AI workspace;
- `FN-VOC-MARKET`, `FN-VOC-PRODUCT`, `FN-VOC-SALES`;
- `FN-ASSET` asset library and detail/drill-down capabilities;
- `FN-COMPETITOR` competitor accounts, works, interpretations and reports;
- `FN-PROFILE` KOL and comment-user profile maintenance;
- `FN-TASK` imports, ETL flow, AI profile flow and script maintenance;
- `FN-SYSTEM` parameters, prompts, Emoji mapping, Agent error questions and lineage.

Each section includes entry, user goal, input, logic, output, data/API/Agent dependencies, empty/error/cache behavior and current limitations.

- [ ] **Step 4: Write four AI capability sections**

Document:

- `AI-DATA` precise data question;
- `AI-QA` evidence-focused QA with time scope and bounded ReAct revisions;
- `AI-REPORT` fixed event and competitor report outputs, charts, evidence and calculation contracts;
- `AI-INSIGHT` evidence-grounded scenario inference and insufficient-evidence response.

For each, state entry, LangGraph state/nodes, tools, time handling, iteration/contract limits, grounding rules, frontend output and persistence location. Describe competitor reporting as a report subtype, not a fifth semantic AI capability.

- [ ] **Step 5: Run coverage tests and commit**

Run: `$env:PYTHONPATH='.'; pytest tests/test_system_documentation.py -q`

Expected: database and frontend-route coverage pass; root README stale-text check may remain failing.

```bash
git add docs/system/functional-overview.md tests/test_system_documentation.py
git commit -m "docs: add complete system functional overview"
```

### Task 4: Root README refresh and final verification

**Files:**
- Modify: `README.md`
- Modify: `docs/system/README.md`
- Test: `tests/test_system_documentation.py`

**Interfaces:**
- Consumes: the two completed system documents.
- Produces: current project entry point and passing documentation checks.

- [ ] **Step 1: Refresh root README**

Replace the obsolete first-stage-only statement with the current architecture and modules. Keep verified setup commands for:

- Python dependency installation and database initialization;
- FastAPI backend startup;
- Next.js frontend dependency installation and development startup;
- event VOC ETL execution.

Link `docs/system/README.md`, `database-dictionary.md`, and `functional-overview.md`. Do not show a real password in the database URL example; use environment-variable or placeholder notation.

- [ ] **Step 2: Add document provenance**

Update `docs/system/README.md` with the documentation date and the branch/commit context without claiming an immutable row count or runtime state.

- [ ] **Step 3: Run documentation and repository verification**

Run: `$env:PYTHONPATH='.'; pytest tests/test_system_documentation.py -q`

Expected: PASS.

Run: `$env:PYTHONPATH='.'; pytest -q`

Expected: all repository tests pass.

Run: `git diff --check`

Expected: exit code 0.

- [ ] **Step 4: Perform manual quality review**

Check:

- every documented table exists in code or actual PostgreSQL;
- every page route has a function entry;
- Agent descriptions match graph and tool code;
- no credentials, placeholders, fabricated capabilities or fixed live row counts appear;
- Markdown headings, internal links and tables render coherently.

- [ ] **Step 5: Commit**

```bash
git add README.md docs/system/README.md tests/test_system_documentation.py
git commit -m "docs: refresh project documentation index"
```

