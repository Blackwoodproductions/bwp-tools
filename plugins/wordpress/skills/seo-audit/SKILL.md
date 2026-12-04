---
name: seo-audit
description: Audit and fix a CADE domain's WordPress site in one run, in a fixed order - read CADE's Site health audit (offer a new crawl and audit when the last run is older than 7 days or missing), check the home page and the pages behind indexing findings for what keeps them out of Google, show one plan with indexing blockers first, fix the chosen parts through fix-site-health and seo-fields with each skill's own yes, clear only the caches of changed pages, then offer a new audit and report every change with its undo. Never starts humanizing. Reads for every operator; writes for cade-mcp admins. Use for "audit and fix {domain}", "run an SEO audit on {domain}", "full SEO check of {domain}", "check {domain}'s SEO and fix what you can". Not a Search Console audit (that is the seo-gsc-wizard plugin), and not page speed (that is the fix-page-speed skill).
---

# Auditing and fixing a whole site

This skill runs the other `wordpress` skills in a fixed order, so one request covers the audit, indexing, the fixes
and the cache. It owns no tool and no route: each step makes its calls the way the named skill makes them, and that
skill keeps its own steps, above all showing the change and waiting for a yes. Load each skill when its step comes:
`fix-site-health`, `indexing-blockers`, `seo-fields`, `clear-cache`, and `manage` for the connection and write
mechanics.

Indexing comes before every page fix: a title or description does nothing on a page Google cannot index.

## 1. The audit run

`api_get("/domains/{domain}/audits/latest")`. `crawled_at` is how old the evidence is.

- `404 NO_AUDIT_RUN`, or `crawled_at` more than 7 days ago: say so, and offer a new crawl and audit. After a yes
  (admins only):

  ```
  api_write("POST", "/domains/{domain}/crawls", confirm_path="/domains/{domain}/crawls", body={"refresh": true})
  ```

  Then `api_get("/domains/{domain}/audits/progress")` every 30 seconds or slower, telling the person the `step` when
  it changes. `idle` with a new run in `latest` means it finished. `failed`, or `idle` with the same run as before,
  means it did not: say so.
- No yes, not an admin, or the run did not finish: go on with the last run and put its date at the top of the plan.
  With no run at all, stop: there is nothing to plan from.

Read the findings and the fixes already made as `fix-site-health` reads them ("Read the run").

## 2. Indexing

Run `indexing-blockers` once, on the home page (`/`) plus each page listed under findings 1.04, 1.06, 1.07, 1.08 and
1.13: at most 10 paths in all. With more, keep the home page and the pages of the most severe findings, and say which
pages were not checked. With a shell, the outside view is its script, one run for all the paths; without one, its
thinner view. The inside view is one diagnostics call per path.

Sort each page with that skill's verdict test. A **confirmed** or **likely** blocker goes to the top of the plan.
Every page it blocks is **held**: no page fix on it until the blocker is cleared. A person who asks to fix a held
page anyway, after hearing why it waits, gets the fix: say it does nothing in Google until the blocker is cleared, and
keep the blocker at the top of the report. A site-wide cause ("Discourage
search engines", a maintenance page, robots.txt disallowing everything, a firewall blocking every visitor) holds every
page. An **unproven** verdict holds nothing; it asks for the Search Console check.

## 3. The plan

One table, in this order:

1. **Indexing blockers:** page or "whole site", verdict, confidence, cause, and the fix and who makes it, from
   `indexing-blockers`' Fixes table.
2. **Findings `fix-site-health` can fix**, most severe first, sorted with its `references/check-fixes.md`. Mark each
   page held behind a blocker as "held".
3. **SEO field and setting changes** not tied to one finding: a blocker's noindex on a page or post type, a title
   template that fixes many pages at once. These go through `seo-fields`.
4. **Needs a person**, with the reason in a few words and the finding's `fix` text.

Advisory findings (`judgement: true`) go in a short list after the table, marked "only if you ask". A page whose text
reads as machine-written may get a note that the `humanize` skill exists; this skill never starts it.

Ask which parts to fix. The default is the blockers, then the fixable findings, most severe first. A person may also
want the report only: end with step 6's report and nothing written.

## 4. Fix

Hand each chosen group to its skill, one at a time, and follow that skill's steps in full:

| Group | Skill |
|---|---|
| A finding | `fix-site-health`, one finding at a time, each write with its `audit_fix` |
| A blocker's noindex or a setting not tied to a finding | `seo-fields` |
| "Discourage search engines" | `manage`: a `settings` write of `{"blog_public": 1}`, when `api_get("{wp}/settings")` lists `blog_public`, with `audit_fix` for 1.06 and no `page_url` (it is not about one page); without the field, the person unticks it in wp-admin |
| A blocker another plugin causes | only what `indexing-blockers` sends to `manage`, after its own yes |
| A blocker a person must clear | tell the person what to change and where; wait for them |

Each skill shows its own table and asks its own yes. A yes covers that table only; nothing carries over to the next
group.

**Clearing a blocker.** When its fix is done (written and read back, or the person says they changed it), run the
indexing check again on one blocked page: the diagnostics call, and the outside view for that one path. Clear: the
held pages are released and their fixes may go ahead. Still there: say so, and keep them held. Clear inside but still
there from outside: fetch the page with `?v=` as `clear-cache` step 1 does. New with `?v=` means a cache holds the old
page: for a site-wide blocker that is step 5's one whole-site clear, made now; then fetch again.

## 5. Cache

Only for pages that changed:

- A `seo-fields` page write already cleared that page's cache (its answer's `cache`).
- Every other changed page: fetch it from outside as `clear-cache` step 1 does. Clear only a page that still shows
  the old version, one page at a time.
- A settings write through `seo-fields` ends with that skill's one whole-site clear (its step 4): that is this step's
  clear, not a second one.
- A site-wide change (a `settings` write, or a person clearing a site-wide blocker): when pages still show the old
  version from outside, one whole-site clear, once, after the last such change. It covers every page, so no page
  clears after it, unless a page changes later.

Never clear a page that did not change.

## 6. Close

Report, in one list:

- every change, page by page: what changed, the finding it fixes, and its undo (a `seo-fields` write's `previous`
  and new `version`; for a wp/v2 write the old values, as `manage` says);
- what is still held, and why;
- a change a person made in wp-admin, which has no fix record: the next audit shows it;
- what needs a person, with the finding's `fix` text as the instruction to pass on;
- the Search Console checks asked for.

Then offer a new crawl and audit to confirm the fixes (step 1's call, admins only). After it finishes,
`api_get("/domains/{domain}/audits/fixes")` shows each fix as `confirmed` or `still_failing`.

## Never

- Start humanizing, or reword text, as part of the audit.
- Fix a page behind a blocker that is not cleared, unless the person asks for it after hearing why it waits.
- Skip a skill's own yes, or let one yes cover two groups.
- Run the indexing script in a loop, or for more than 10 pages.
- Clear the whole site for a page change.
- Start a crawl without a yes.
