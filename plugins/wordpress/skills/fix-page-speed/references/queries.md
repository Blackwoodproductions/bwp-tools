# Queries

All run through `execute_sql_cade` (the `bwp-core` plugin's read-only database connector): 30-second limit, no row
cap. Fill each `<placeholder>` before running. `<domain>` is the only text that goes into SQL, and only after the
check in SKILL.md, "Find the site": lower case, and nothing but the letters a to z, digits, dots and hyphens.
`<run_id>` is a `run_id` Q1 returned. Q3b takes one more piece of text, with its own check.

Never select the `mobile` or `desktop` columns themselves: each holds about 30 KB a page. These queries count inside
the database and return a few rows.

A strategy that was not stored appears two ways, as a database null and as a JSON `null` value. `IS NULL` misses the
second, so every test here is `jsonb_typeof(...) = 'object'`.

## Q1 — the domain and its runs

```sql
SELECT d.domain AS cade_domain, r.id AS run_id, r.status, r.trigger, r.error_code,
       r.total_pages, r.pages_done, r.started_at, r.finished_at,
       round(EXTRACT(epoch FROM now() - r.started_at) / 3600) AS age_hours,
       (r.status = 'running'
        AND r.updated_at < (now() AT TIME ZONE 'utc') - interval '30 minutes') AS stalled,
       CASE WHEN r.status = 'done' THEN
         GREATEST(0, EXTRACT(epoch FROM r.started_at + interval '24 hours' - now()))::int
       END AS blocks_for_seconds
FROM domains d LEFT JOIN pagespeed_runs r ON r.domain_id = d.id
WHERE d.id = (SELECT id FROM domains
              WHERE bwp_domain = '<domain>' OR domain = '<domain>'
              ORDER BY (bwp_domain = '<domain>') DESC NULLS LAST
              LIMIT 1)
ORDER BY r.started_at DESC NULLS LAST;
```

- **No rows:** CADE has no such domain. **One row with an empty `run_id`:** the domain has never been measured.
- The lookup is CADE's own: `bwp_domain` first, then `domain`. So the routes, given the same name, reach the same row.
- `stalled` is CADE's rule for a run that died: `running` with no heartbeat for 30 minutes. Read it as failed.
  (`updated_at` has no zone and is UTC, hence the conversion; `started_at` and `finished_at` carry a zone.)
- `blocks_for_seconds` is how long the newest `done` run still blocks a new one: CADE refuses a run for 24 hours from
  the **start** of the newest completed run. 0 means a run can start. A failed run never blocks.
- `age_hours` is how old the run is. Say it; do not work it out from the timestamps.

## Q2 — site summary for one run

```sql
SELECT count(*) AS pages,
       count(*) FILTER (WHERE p.status = 'failed') AS failed,
       count(*) FILTER (WHERE jsonb_typeof(p.summary->'mobile') = 'object') AS mobile_measured,
       count(*) FILTER (WHERE jsonb_typeof(p.summary->'desktop') = 'object') AS desktop_measured,
       count(*) FILTER (WHERE jsonb_typeof(p.summary #> '{mobile,score}') = 'number') AS mobile_scored,
       count(*) FILTER (WHERE jsonb_typeof(p.summary #> '{desktop,score}') = 'number') AS desktop_scored,
       round(avg((p.summary #>> '{mobile,score}')::numeric)) AS mobile_avg,
       round(avg((p.summary #>> '{desktop,score}')::numeric)) AS desktop_avg,
       count(*) FILTER (WHERE (p.summary #>> '{mobile,score}')::int < 50) AS mobile_poor,
       count(*) FILTER (WHERE (p.summary #>> '{mobile,score}')::int BETWEEN 50 AND 89) AS mobile_middling,
       count(*) FILTER (WHERE (p.summary #>> '{mobile,score}')::int >= 90) AS mobile_good,
       count(*) FILTER (WHERE (p.summary #>> '{desktop,score}')::int < 50) AS desktop_poor,
       count(*) FILTER (WHERE (p.summary #>> '{desktop,score}')::int BETWEEN 50 AND 89) AS desktop_middling,
       count(*) FILTER (WHERE (p.summary #>> '{desktop,score}')::int >= 90) AS desktop_good
FROM pagespeed_pages p
WHERE p.run_id = '<run_id>';
```

`measured` is pages with a stored result for that strategy; `scored` is those Google gave a performance score. They
usually match. The bands are Google's: poor under 50, middling 50 to 89, good 90 and up.

## Q3 — worst pages

```sql
SELECT p.id AS page_id, p.url,
       (p.summary #>> '{mobile,score}')::int AS mobile_score,
       (p.summary #>> '{desktop,score}')::int AS desktop_score,
       jsonb_path_query_first(p.summary,
         '$.mobile.metrics[*] ? (@.id == "largest-contentful-paint").display_value') #>> '{}' AS mobile_lcp,
       jsonb_path_query_first(p.summary,
         '$.mobile.metrics[*] ? (@.id == "total-blocking-time").display_value') #>> '{}' AS mobile_tbt,
       jsonb_path_query_first(p.summary,
         '$.mobile.metrics[*] ? (@.id == "cumulative-layout-shift").display_value') #>> '{}' AS mobile_cls
FROM pagespeed_pages p
WHERE p.run_id = '<run_id>'
ORDER BY mobile_score ASC NULLS LAST, p.url
LIMIT 10;
```

Raise the `LIMIT` when the person asks for more. Keep the aliases `mobile_score` and `desktop_score`: the table has
columns named `mobile` and `desktop`, and an alias of the same name could make a later `ORDER BY` sort by the wrong
one. The other metric ids are `first-contentful-paint` and `speed-index`.

## Q3b — worst pages under one path

When the person asks for the slowest page in one part of the site ("the slowest FAQ page", "the slowest under
/services/").

```sql
SELECT p.id AS page_id, p.url,
       (p.summary #>> '{mobile,score}')::int AS mobile_score,
       (p.summary #>> '{desktop,score}')::int AS desktop_score
FROM pagespeed_pages p
WHERE p.run_id = '<run_id>'
  AND split_part(regexp_replace(p.url, '^https?://[^/]+/', ''), '/', 1) = '<first_path_part>'
ORDER BY mobile_score ASC NULLS LAST, p.url
LIMIT 10;
```

`<first_path_part>` is the first part of the path, without slashes: `cade-faq`, `services`. It comes from the person
or from the site (the FAQ `slug`), so check it before use, as the domain is checked: only the letters a to z, digits
and hyphens. Refuse anything else.

## Q4 — findings across the run, mobile

```sql
SELECT f->>'id' AS finding, min(f->>'title') AS title, count(*) AS pages
FROM pagespeed_pages p
CROSS JOIN LATERAL jsonb_array_elements(p.mobile->'findings') f
WHERE p.run_id = '<run_id>'
  AND jsonb_typeof(p.mobile->'findings') = 'array'
GROUP BY 1
ORDER BY pages DESC, finding;
```

One row per finding. A finding appears once on a page, so `pages` is the number of pages it is on.

## Q5 — findings across the run, desktop

Q4 with `p.desktop` in place of `p.mobile`, both times.

## Q6 — pages whose findings were not stored

```sql
SELECT count(*) FILTER (WHERE jsonb_typeof(p.mobile) = 'object'
                          AND NOT p.mobile ? 'findings') AS mobile_findings_absent,
       count(*) FILTER (WHERE jsonb_typeof(p.desktop) = 'object'
                          AND NOT p.desktop ? 'findings') AS desktop_findings_absent,
       count(*) FILTER (WHERE p.mobile IS NULL
                          OR jsonb_typeof(p.mobile) <> 'object') AS mobile_not_stored,
       count(*) FILTER (WHERE p.desktop IS NULL
                          OR jsonb_typeof(p.desktop) <> 'object') AS desktop_not_stored
FROM pagespeed_pages p
WHERE p.run_id = '<run_id>';
```

- `findings_absent`: a result is stored but holds no `findings` key. Either the run predates findings (they were first
  stored on 2026-12-04 13:35 UTC) or CADE could not read Google's answer for that page.
- `not_stored`: no result for that strategy. It failed, or the run was replaced by a newer one and CADE emptied its
  detail. SKILL.md, "Check what came back", tells those apart.
