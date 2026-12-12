---
name: ranking-db-queries
description: >-
  Run safe, read-only SQL against the Ranking Service production database through
  the bwp-core DBHub MCP server: the live Postgres `reports` (since 2026-12-12),
  the old MariaDB `bwp_ranking_service` (frozen at the move, read-only) and the
  external `bwp_seo` DB the auto-queue reads. Use whenever the user asks to query the
  prod ranking db, look up or count rows, run ad-hoc SELECTs or audit data: "how
  many reports are PENDING", "show me failed serp tasks", "score history for
  keyword X", "why wasn't domain X auto-queued", "select from serp_reports",
  "audit DataForSEO costs", or "ranking-db-queries". Column reference is the
  ranking-service repo (`app/models/*.py`; external tables in
  `app/models/external/`). Four-layer read-only contract (database role + READ
  ONLY transaction + DBHub classifier + timeout); never mutates production. Admins
  can also re-queue, re-score or re-run one engine of a domain's report
  ("re-queue the ranking report", "report got stuck", "re-run bing for
  {domain}", "the google SERPs were bad") through the cade-mcp ranking_queue /
  ranking_rescore / ranking_rerun tools.
---

# ranking-db-queries

Read-only SQL access to the Ranking Service production database. One job, done safely.

- **Tools** — provided by the `bwp-core` plugin's `dbhub` MCP server (full ids: `mcp__plugin_bwp-core_dbhub__<tool>`). Two sources:
  - **`reports` (default, live)** — ranking-service's own Postgres since 2026-12-12 18:10 UTC:
    - `execute_sql_reports` `{ "sql": "..." }` — read-only, 30 s timeout, no row cap.
    - `search_objects_reports` `{ "object_type": "table|view|column|index", "pattern": "serp%", "detail_level": "names|summary|full", "table": "..." }` — progressive disclosure: `names` first, `full` only for the one table you need.
    - `explain_sql_reports` `{ "sql": "..." }` — returns the plan **without executing**.
  - **`ranking` (old, frozen)** — the MariaDB `bwp_ranking_service` as it stood at the move (18:06 UTC), plus `bwp_seo` by qualified name: `execute_sql_ranking`, `search_objects_ranking`, `explain_sql_ranking`. Use it for `bwp_seo` (auto-queue eligibility) and for comparing with pre-move data, never for current reports. It is read-only for everyone until it is dropped (about 2027-03-12).
- **Schema reference**: `references/schema.md` — table catalog for `bwp_ranking_service` and the relevant `bwp_seo` tables, verified against live prod. Load when you need column-level detail.
- **Query recipes**: `references/recipes.md` — read-only SELECTs grouped by area (domains/keywords, pipeline health, failures, costs, scores, auto-queue). Load when the user's request matches a common pattern — copy a recipe and narrow the `WHERE` rather than starting from scratch.
- **Connection**: the `bwp-core` plugin points at the hosted DBHub gateway (`https://dbhub.imagehosting.space/mcp`); access is gated by a one-time company Google sign-in (Pomerium), so there is nothing to configure per call.

## Database identity

Three databases, two servers:

1. **`reports`** (Postgres 16, source `reports`, the default) — ranking-service's own database since 2026-12-12: `domain`, `keywords`, `serp_reports`, `serp_tasks`, `serp_rank_scores`, `email_notifications`, `report_movement_summary`, `platform_events`, plus `alembic_version`. The schema is owned by the ranking-service repo: `app/models/*.py` + `app/core/enums.py` + Alembic migrations are the authoritative column reference.
2. **`bwp_ranking_service`** (MariaDB, source `ranking`) — the same tables as they stood at the move, frozen. Triggers refuse every write.
3. **`bwp_seo`** (MariaDB, same server as 2) — the external legacy DB the auto-queue reads (~52 tables). Reach it from the `ranking` source with **qualified names** (`bwp_seo.bwp_domains`). The 5 tables ranking-service reads are modeled read-only in `app/models/external/*.py`: `bwp_domains`, `bwp_domain_settings`, `bwp_services`, `bwp_bubblefeed`, `bwp_bubblefeedsupport`. For anything else, use live discovery (`SHOW COLUMNS FROM bwp_seo.<table>`).

**No join from `reports` to `bwp_seo`** — they are on different servers. Ask each its own question (`execute_sql_reports` for reports and scores, `execute_sql_ranking` for `bwp_seo.*`) and put the answers together by domain name.

**Gotchas on `reports`:**
- **Enum casing:** enum columns hold the UPPERCASE Python enum *names*, as before — `WHERE status = 'PENDING'`, never `'pending'`.
- **Timestamps are naive UTC** (`timestamp`, no zone). Compare with `now() at time zone 'utc'`, not `now()`. (On the old MariaDB, `NOW()` is New York time while the rows hold UTC.)
- **Names are normalised:** `domain.domain` is lower case with no leading `www.`; `keywords.keyword` is lower case. Match with `lower()` and strip `www.` from what the user gives you.
- **Platform sites:** `domain.site_id` is set for sites the platform knows (157 imported). A row is platform-fed only when `site_id IS NOT NULL AND entitlement_active`; every other row is still scheduled from `bwp_seo`. `hosts`, `ranking_reports_per_month`, `period_start`/`period_end` and `keywords.platform_keyword_id` / `removed_at` belong to that path.

See `references/schema.md`.

## Environment selection

**The MCP connection is prod only.** If the user says "staging" / "stg" / "local" / "dev", do **not** run it against the `reports` or `ranking` source — tell the user non-prod isn't wired to this skill.

## When to use

Trigger on any "look at the prod ranking data" request. Examples:

- "How many reports are stuck in IN_PROCESS?"
- "Show me the FAILED serp_tasks for report X and their failure reasons"
- "What did we spend on DataForSEO yesterday?"
- "Score history for keyword 'plumber near me' on example.com"
- "Why wasn't example.com auto-queued?" (→ `bwp_seo` eligibility chain)
- "Run this SELECT on the prod ranking db"

If the user wants source-code investigation, that lives in `Read` / `Grep` and `code-explorer`. This skill may be one *input* into a larger investigation — but it is not the orchestrator.

## Safety contract — read-only by construction

Four layers. Any single layer being bypassed leaves the others standing:

1. **Database role** — both read sources connect as `claude_readonly` (`SELECT` only). On `reports` its sessions are also read-only by default, over TLS checked against the server's certificate.
2. **READ ONLY transaction** — DBHub runs every `execute_sql_*` inside a read-only transaction and rolls it back. Postgres refuses writes with "cannot execute ... in a read-only transaction"; MariaDB with error `1792`.
3. **SQL classifier** — DBHub strips comments and string literals, allows only statements starting with `SELECT / WITH / EXPLAIN / SHOW / DESCRIBE / DESC`, and rejects any mutating keyword (`INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|TRUNCATE|MERGE|GRANT|REVOKE|RENAME|REPLACE INTO`) anywhere in the body — including inside CTEs. On MariaDB, DDL implicitly commits and is stopped **only** by this layer, so layer 1 matters.
4. **Timeout** — `query_timeout = 30` s. No row cap.

If a call is rejected, that's the guardrail doing its job — rephrase, don't try to bypass.

### Server side (operator)

The `claude_readonly` / `claude_rw` DB users, their secrets and the DBHub deploy live in `seo-money-deployments` — see `docs/setup-dbhub-tutorial.md` there.

## How to query

```jsonc
// Simple query — always carry a LIMIT (aggregate where you can)
execute_sql_reports    { "sql": "SELECT status, COUNT(*) FROM serp_reports GROUP BY status" }

// Recent reports — naive UTC, so compare in UTC
execute_sql_reports    { "sql": "SELECT d.domain, r.status, r.date_recorded FROM serp_reports r JOIN domain d ON d.id = r.domain_id WHERE r.date_recorded > now() at time zone 'utc' - interval '1 day' ORDER BY r.date_recorded DESC LIMIT 20" }

// External bwp_seo DB — the old source, qualified table (auto-queue investigations)
execute_sql_ranking    { "sql": "SELECT id, domain_name, status, deleted, skipfeedchecker FROM bwp_seo.bwp_domains WHERE domain_name = 'example.com' LIMIT 1" }

// Plan only (never executes)
explain_sql_reports    { "sql": "SELECT ... big join ..." }

// Discover columns of one table
search_objects_reports { "object_type": "column", "table": "serp_tasks", "detail_level": "summary" }

// Wide row — project the columns instead of SELECT *
execute_sql_reports    { "sql": "SELECT id, status, failure_reason, created_at FROM serp_tasks WHERE id = '<uuid>'" }
```

One statement per call. Results come back as JSON rows; relay them as a compact table.

## Updating rows (explicit request only)

Reads never mutate. Updates go through a **separate** tool, `execute_sql_reports_rw`, provided by the `bwp-rw` plugin (Claude Code only — it prompts each person for their own token; Desktop/Cowork users have read access only). Rules:

1. Only when the user explicitly asks to change data. Never "fix" something you noticed while reading.
2. `SELECT` the exact rows first with `execute_sql_reports` and show them to the user.
3. One `UPDATE … WHERE <primary key>` per call — never a bare `UPDATE`, never a range unless the user spelled it out. Relay the affected-row count back.
4. The DB user (`claude_rw`) can only `SELECT` and `UPDATE`: `INSERT`, `DELETE`, `TRUNCATE` and DDL are refused by the engine — don't try.
5. If `execute_sql_reports_rw` isn't available, say so: the user installs `bwp-rw@bwp-tools` and enters their token (`/plugin` → bwp-rw → configuration).
6. `execute_sql_ranking_rw` reaches only the old, frozen MariaDB: it refuses every write there. Never use it.

```jsonc
execute_sql_reports     { "sql": "SELECT id, status, failure_reason FROM serp_tasks WHERE id = '<uuid>'" }      // 1. look
execute_sql_reports_rw  { "sql": "UPDATE serp_tasks SET status = 'PENDING' WHERE id = '<uuid>'" }      // 2. change, after confirmation
```

## Re-queue, re-score or re-run a report (admins only)

A report can't be deleted or rebuilt with SQL (no INSERT/DELETE grant). Three **cade-mcp** connector tools reach ranking-service's admin API instead. All refuse anyone not in cade-mcp's admin list, and all need `confirm_domain` to repeat `domain` exactly. Each call is audited.

- **`ranking_queue { domain, confirm_domain }`** queues a **new** report, which costs about $0.50 of DataForSEO calls. "Task queued" only means the Celery task was sent. The worker still refuses a domain that already has a PENDING or IN_PROCESS report, and one that isn't active in `bwp_seo`. Confirm it landed: `SELECT id, status, created_at FROM serp_reports WHERE domain_id = '<id>' ORDER BY created_at DESC LIMIT 2`.
- **`ranking_rescore { domain, confirm_domain }`** deletes the **latest** report's scores, resets its tasks to COLLECTED and sets it IN_PROCESS, so the scorer re-runs on SERP data already fetched. Nothing new is bought. Use it after a scoring fix, not when the SERPs themselves were bad. While that report is IN_PROCESS, `ranking_queue` is refused.
- **`ranking_rerun { domain, confirm_domain, engine, serp_type? }`** fetches one engine's SERPs (`google`, `bing` or `yahoo`) **again** for the **latest** report and re-scores them. `serp_type` (`organic` or `images`) narrows it; without it all of that engine's tasks re-run. It buys new SERPs for that engine only; the other engines' tasks and scores stay. The report goes PENDING and is hidden from clients until it is PROCESSED again (~20-45 min); it keeps its original `completed_at`, so no second "report ready" email goes out. Refused (409) while the latest report isn't PROCESSED. Confirm it finished: `SELECT search_engine, serp_type, status, COUNT(*) FROM serp_tasks WHERE report_id = '<id>' GROUP BY 1, 2, 3`.

Which one: **rescore** after a scoring fix (buys nothing), **re-run** when one engine's SERPs were bad (buys that engine only), **queue** for a whole new report (buys all four checks).

A bad report (e.g. PROCESSED with far fewer scores than the previous one) doesn't block a new one; just queue. Before queuing or re-running, confirm with the user: both spend money. A non-admin is refused; tell them to ask an admin.

## Query etiquette

You're talking to prod. Be polite:

- **Inspect before guessing.** Open `app/models/*.py` (or `app/models/external/*.py` for bwp_seo), use `search_objects_reports` (`search_objects_ranking` for `bwp_seo`). Don't fish.
- **Enum literals are UPPERCASE names** in SQL (`'PENDING'`, `'QUEUED'`, `'GOOGLE'`, `'ORGANIC'`) even though the Python enum values are lowercase.
- **Aggregate before listing.** `SELECT status, COUNT(*) FROM serp_tasks GROUP BY status` beats 1000 raw rows.
- **EXPLAIN first** on joins across the big tables (`serp_tasks` ~1.1M and `serp_rank_scores` ~660K at the move; `bwp_seo.bwp_log_page` ~6.2M and `bwp_seo.bwp_modification_log` ~1.1M) — `explain_sql_reports` / `explain_sql_ranking` return the plan without executing.
- **PII lives in bwp_seo**, not the ranking DB. Never `SELECT *` on `bwp_seo.bwp_register` or `bwp_seo.bwp_creditcardinfo`; project columns and mask emails/card data when relaying results.
- **One question per query.** Two simple queries the user can verify beat one clever join they have to reverse-engineer.

## Schema discovery snippets

When `references/schema.md` and `search_objects_reports` don't have what you need. On `reports` (Postgres):

```sql
-- Columns of a table
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'serp_tasks'
ORDER BY ordinal_position;

-- Approximate row counts (no scan)
SELECT relname, n_live_tup FROM pg_stat_user_tables ORDER BY n_live_tup DESC;

-- Indexes of a table
SELECT indexname, indexdef FROM pg_indexes WHERE tablename = 'serp_reports';
```

On the old MariaDB (`execute_sql_ranking`; swap the `table_schema` literal for `bwp_seo` when exploring the external DB):

```sql
-- Tables in the database
SHOW TABLES;

-- Columns of a table (compact)
SHOW COLUMNS FROM serp_tasks;

-- Columns with full info
SELECT column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'bwp_ranking_service'
  AND table_name = 'serp_tasks'
ORDER BY ordinal_position;

-- Index list for a table
SHOW INDEXES FROM serp_reports;

-- Approximate row count (information_schema, no scan)
SELECT table_name, table_rows
FROM information_schema.tables
WHERE table_schema = 'bwp_ranking_service'
ORDER BY table_rows DESC
LIMIT 25;

-- Foreign keys for a table
SELECT column_name, referenced_table_name, referenced_column_name
FROM information_schema.key_column_usage
WHERE table_schema = 'bwp_ranking_service'
  AND table_name = 'serp_tasks'
  AND referenced_table_name IS NOT NULL;
```

## What this skill is NOT

- **Not a CADE client** — for the CADE/sara content service, use the `cade-db-queries` skill (cade plugin).
- **Not the dashboard client** — for general `bwp_seo` questions, prefer the `seolocal-db-queries` skill (seolocal plugin); this skill only reaches into `bwp_seo` for auto-queue eligibility.
- **Not a code reader** — for source-level analysis, use `Read` / `Grep`.
- **Not an investigation orchestrator** — that's a higher-level workflow that may *call* this skill alongside others.
- **Not a general write path** — SQL writes are `UPDATE` through `execute_sql_reports_rw` only (see *Updating rows*); INSERT, DELETE and DDL are impossible by DB grant. Queuing, re-scoring and re-running go through the admin-only cade-mcp tools (see *Re-queue, re-score or re-run a report*). Anything else the user runs themselves (or via Alembic).
