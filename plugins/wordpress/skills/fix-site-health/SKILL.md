---
name: fix-site-health
description: Fix a CADE domain's SEO audit (Site health) findings on its WordPress site - read the latest run, sort each finding into what a WordPress write can fix and what needs a person, then fix one finding at a time after the person's yes, record each change with the finding it fixes, and offer a new crawl and audit to confirm. Reads for every operator; writes for cade-mcp admins. Also works a Site health fixes job (task type site_health_fix), in which CADE runs or reuses the audit, you write the plan, a person approves it item by item, and each chosen fix goes out with job_write. Use for "fix the site health of {domain}", "fix the audit findings on {domain}", "what can you fix from the audit", "fix the titles the audit flagged", "were my fixes confirmed", "start site health fixes on {domain}", "work site health fix job {id}", and when a claimed job's task type is site_health_fix. Not page speed (PageSpeed scores and findings are the fix-page-speed skill).
---

# Fixing Site health findings

The SEO audit lists what is wrong with a site. This skill fixes the findings a WordPress write can fix, and lists
the rest for a person. It writes through the WordPress route, so every step of the `manage` skill applies: read
first, show the change, wait for a yes, send it, read it back. Load `manage` for write mechanics, undo and refusals,
and `references/check-fixes.md` before you plan.

Two ways to work it. In the chat, below, each finding gets its own yes. As a job ([Site health fixes job](#site-health-fixes-job)),
the person approves a whole plan item by item, in the chat or in the dashboard, and the job keeps the record. Use the
job when the person names one, starts one, or asks for it.

## Read the run

```
api_get("/domains/{domain}/audits/latest")
api_get("/domains/{domain}/audits/{id}/findings", {"per_page": 100})
api_get("/domains/{domain}/audits/fixes")
```

- `latest` gives the score, `crawled_at` (how old the evidence is) and the unmeasured checks. A `404 NO_AUDIT_RUN`
  means no audit has run: offer a new run (see Close) and stop.
- Each finding has its check, result, severity, `judgement` (advisory, left out of the score), `fix`, and up to 50
  `pages` with what was seen on each.
- `fixes` lists changes already made, with `state`: `waiting` (no crawl since), `confirmed` or `still_failing`. Skip a
  page that has a `waiting` fix for the same check, and say so. A `still_failing` fix is worth a second look: read the
  page and the finding's detail to see why.

## Find the connection

`api_get("/domains/{domain}/platform-connections")`; use the one whose `platform_type` is `wordpress`, and
`api_get("{wp}")` for its access level. A domain with no WordPress connection gets the plan as a report only: every
finding is listed with its fix for a person, and nothing is written.

Also find out which SEO plugin the site runs (`references/check-fixes.md`, "SEO plugin fields"): it decides whether
titles, descriptions, canonicals and noindex can be written.

## Plan

Sort every finding into one of three groups with `references/check-fixes.md`:

- **I can fix** - every listed page can be fixed with a write.
- **I can fix part** - some pages or some of the fix; say which part needs a person.
- **Needs a person** - with the reason in a few words (the theme, redirects, robots.txt, the server, no SEO plugin,
  an article CADE publishes).

Show the plan as one table, most severe first: check, title, pages, group, and the reason for each manual one. Advisory
findings go in their own short list at the end, marked "only if you ask". Unmeasured checks are not findings: leave
them out.

Ask which findings to start with. The default is the fixable ones, most severe first.

## Fix one finding at a time

For each finding the person picked:

1. **Read every affected page** with `context=edit`: the item behind each URL (`references/check-fixes.md`, "Finding
   the WordPress item behind a URL").
2. **Work out the change** for each page from the finding's `fix` and what the page holds now. Keep everything else
   on the page as it is.
3. **Show it once for the whole finding:** a table of page, field, current value, new value. For content, show the
   changed passage only.
4. **Ask once.** One yes covers the writes listed in that table and nothing else. A new page, field or value needs a
   new yes.
5. **Send each write with the finding it fixes:**

   ```
   api_write("POST", "{wp}/{type}/{id}", confirm_path="{wp}/{type}/{id}",
             body={"confirm_route": "{type}/{id}",
                   "body": {the fields that change},
                   "audit_fix": {"check_id": "4.03", "page_url": "{the page as the finding lists it}",
                                 "summary": "Title shortened from 74 to 58 characters"}})
   ```

   `{type}` is `pages` or `posts`, as the lookup found the item. `summary` is one line, under 300 characters, that a site owner can read: what changed, with the old and new
   value when short. Leave out `page_url` only for a fix that is not about one page. The report lists the change until
   a run confirms it.
   A title, description, canonical or noindex goes through `seo-toolkit/seo-fields/{id}` instead, with the same
   `audit_fix` (`references/check-fixes.md`, "SEO plugin fields").
6. **Read it back.** Check the field holds the new value: a 200 is no proof. For SEO fields compare `effective`. If it
   did not take, say so and move the finding to "needs a person".

Then go to the next finding.

## Close

Say what was fixed, page by page, what was left and why, and what needs a person, with the finding's `fix` text as
the instruction to pass on.

A fix reads `waiting` until a new crawl and audit run. Offer one: `api_write("POST", "/domains/{domain}/crawls",
confirm_path="/domains/{domain}/crawls", body={"refresh": true})` starts a crawl and the audit after it (admins). After
it finishes, `api_get("/domains/{domain}/audits/fixes")` shows each fix as `confirmed` or `still_failing`.

## Site health fixes job

A Site health fixes job (`site_health_fix`) has three stages. CADE runs `audit`; `plan` and `fixes` are yours. CADE
checks each submission and gates each write, and every write the site accepts joins the fix log under its finding. The
site changes only between the plan's approval and the `fixes` submission, and only for the items a person chose.
Claiming, `job_submit`'s statuses and watching a job follow `manual:work-jobs`.

### Start

- **A job id:** `job_claim(job_id)`.
- **"Fix the site health of {domain}" as a job:** first `jobs_list(task_type="site_health_fix", domain="{domain}",
  state=null)`. An unfinished one is the run: claim it when it waits, or say where it waits. Otherwise ask "Start a
  Site health fixes job on {domain}?", naming any checks the person gave, and after a yes:

  ```
  jobs_start(task_type="site_health_fix", domains=["{domain}"], confirm_count=1, options={"checks": ["4.03"]})
  ```

  Leave `options` out to fix every finding. Print the job id. `skipped`: that job is already open, so it is the
  unfinished one above: claim it when it waits, or say where it waits. `created`: read the job as below.

**A job this session just started is read first: `job_get(job_id)`.** A job that takes a run already made finishes
`audit` within seconds, so it may be past it by the time you look. A 404 on this read means the job is not visible
yet: read again, one read after another and never in parallel, three reads at most. After a third 404, or on any
other error from the read, say what came back, give the job id and stop: the person comes back with
"work site health fix job {id}".

This read and its table are only for a job that `jobs_start` just answered `created` for. A job id the person gave, an unfinished job the list found, and every later watcher of this job (a plan in review, say) follow the bullets above and `manual:work-jobs`, not this table.

Go by `job_status`:

| `job_status` | Means | Do |
|---|---|---|
| `open`, with `stage` `plan` | `audit` is over and the plan is yours to write | No watcher. `job_claim(job_id)` |
| `processing` or `queued`, whatever `stage` reads (it may be empty) | CADE is running `audit`. A claim now is refused | CADE takes the run of the last 24 hours, or crawls and audits the site (minutes, up to an hour). Watch it as `manual:work-jobs` says. Where you cannot watch, the person comes back with "work site health fix job {id}" |
| `published` | Nothing to fix: the run has no finding the job is about, and the job ended without a plan | Say so |
| `needs_person`, with `stage` `audit` | `audit` failed | Say so: the crawl or the audit did not finish. A person runs it again in the dashboard. Never start a crawl for it yourself |
| Anything else | Not a state a new job should be in | Say its `job_status` and `stage`, give the job id, and stop |

If that claim is refused: on `not_waiting`, read the job once more, go by the table, and claim once more at most; on
`claimed`, another seat holds it, so say so, with the time CADE names, and stop; on any other refusal, say it, give
the job id and stop.

**When the watcher of a new job wakes you, act on the line it printed, by `manual:work-jobs`' table.** For this
watcher, `"turn":"agent"` means the job waits at `plan`: `job_claim(job_id)`. `"turn":"ended"`: read the job once;
`published` with no plan is nothing to fix. A job that reads `needs_person` at `audit` whenever you are asked about
it: `audit` failed, as the table says.

**The packet.** `approved.audit` is the run: `score`, `reused` (a run of the last 24 hours), `finished_at`, and
`findings`, each with `check_id`, `title`, `severity`, `result`, `page_count`, the first 10 `pages` (`url`, `detail`)
and `advice`. `context.named` lists the checks the job names; at `plan`, `context.system_articles` the audit's pages
CADE published (never an item: they change through their own publication); at `fixes`, `context.chosen`.

### plan

Sort each finding with `references/check-fixes.md` as Plan above does, then turn the fixable part into items. Read
every page you change first (`context=edit`), so `current` is what it holds now.

- One item per change: `id` (short, unique: `f1`), `check_id` (the finding), `page_url` (one of the finding's
  `pages`; `null` only for a finding that lists none), `summary` (one line under 300 characters, as the fix log will
  show it), `field` (the `seo-fields` field, or what else the write changes: `content`, `alt_text`, a link), `current`,
  `proposed` (the exact new value). A finding with more pages than its 10 gets items for those 10: the next run lists
  the rest. For a link finding (1.21, 8.03, 8.05) whose fix is a link on another page, `page_url` stays the finding's
  page and `field` names the page that gets the link (`link on /services/`); the write goes to that page.
- `needs_person[]` holds what no write fixes: `check_id`, `page_url`, `reason`, and `instruction`, the finding's
  `advice` as steps.
- Never `warning` or `approval`: CADE writes them.

**Approval**, as `seo-audit`'s: show the plan as one table (id, finding, page, field, now, new), then `needs_person`,
and ask how the person approves.

- **In the chat:** they name items, a finding ("the titles"), all, or none. Submit with `"chat_approval": {"chosen":
  [ids]}`. CADE answers `approved` with the `fixes` packet; `[]` ends the job.
- **Automatically:** before you submit without `chat_approval`, `api_get("/jobs/{job_id}")`. When its `plan` stage
  has `auto_approves: true`, staff opted the domain in: CADE approves at once every item with a `page_url`, except one
  that noindexes the page or changes its canonical, and answers `auto_approved` with the `fixes` packet; whole-site
  items wait. Tell the person before you submit.
- **In the dashboard** (any other domain): submit without `chat_approval` and say "Approve it in the dashboard (Jobs,
  or Audit Tools → Site health), I'll watch." It lands `in_review`; watch it, and on `"turn":"agent"` claim it and go
  on at `fixes`.

### fixes

`context.chosen` lists the items and `approved.plan.items` their values, as a person may have edited them. The
approved plan is the person's yes for each chosen item and only for its `proposed` value: make each through Fix one
finding at a time's steps 1, 5 and 6, without step 4's yes.

Every write is `job_write(job_id, method, route, confirm_route, item_id, body)`, never `api_write`, and never with
`audit_fix`: CADE records the item's finding on the write itself.

```
job_write(job_id="{job_id}", method="POST", route="seo-toolkit/seo-fields/{id}",
          confirm_route="seo-toolkit/seo-fields/{id}", item_id="f1",
          body={"version": "{version}", "fields": {"title": "..."}})
```

Each chosen item gets one outcome: `done` (accepted, and reads back as `proposed`: `read_back: "matches"`), `failed`
(refused or reads back otherwise; `reason`; never retry), `skipped` (`reason`), or `done_by_person`. Submit `fixes`
with `outcomes[]`, then report from `job_get`: each change with its before and after, what failed or was skipped and
why, and `needs_person` with its steps. The fixes read `waiting` in the fix log until the next crawl and audit: offer
one as Close says.

### Unattended runs

When the prompt says "This is an unattended run", `manual:work-jobs`' rules hold, and: submit the plan without
`chat_approval` (`in_review`: write the `RESULT` line and end; `auto_approved`: go on to `fixes`), and send every site
write as `job_write` for the claimed job.

### Refusals

| Answer | Means, and next step |
|---|---|
| `refused`, `not_enabled` | The Site health audit is off for the domain: no job |
| `refused`, `unknown_check` | A check id is not one the audit runs: drop it and ask again |
| `refused`, `no_wordpress_connection` | The domain has no WordPress connection: nothing to fix |
| `refused`, `start_limit` | Three jobs were started on the domain today (UTC). Work the open one, or start tomorrow |
| 409 `JOB_NOT_CLAIMED` | You do not hold the job at `fixes`. Nothing was sent. `job_claim(job_id)` once and send again; on `claimed`, stop |
| 409 `ITEM_NOT_APPROVED` | The item is not in `context.chosen`. Nothing was sent; never send it another way |
| A finding at `job_submit` | It names the field and the fix: a `check_id` that is not a finding of the audit, a page the finding does not list, a whole-site item for a finding that lists pages, an article CADE published, a canonical off the domain, `approval` sent, an outcome missing or extra, a `done` with no accepted write. Fix it and submit again |

## Never

- Rewrite text for an advisory finding (`judgement: true`), or for a thin page, unless the person asks for it by name.
- Delete anything, install or deactivate a plugin, or change a theme.
- Change a slug without a redirect from the old address in place first.
- Change anything outside the pages the finding lists, or more than its fix needs. One exception: for a link
  finding (1.21, 8.03, 8.05) the fix is a link on another page; name that page in the plan, show its change, and
  change it only after the yes.
- Edit an article CADE published (its `meta` holds a filled `cadeID`; an empty one, `""`, is on every post and means nothing) through the WordPress route: CADE rewrites it on its
  next update. Edit its publication with the `cade` skill instead.
- Outside a job, send a write without `audit_fix` while fixing a finding, or with a `check_id` the finding does not
  have. Inside a job, send only `job_write`, never `audit_fix`.
- In a job, write before the plan is approved, for an item not chosen, or with a value other than its `proposed`.
