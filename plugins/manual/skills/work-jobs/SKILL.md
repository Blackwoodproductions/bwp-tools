---
name: work-jobs
description: Work CADE manual-mode jobs through cade-mcp - start jobs, list the queue, claim a job or the next one, follow its packet, submit, fix findings, release, skip or take over, read a job's state, watch a job while it waits for a person, and work unattended runs. Covers every job type (article, site profile, keyword discovery, find keywords, topical map, funnel plan, funnel page, page changes, recommendations, map review, FAQ, summary, feedtext, Assistant audit, Site health fixes, GMB audit). PageSpeed fixes are worked only by name in an attended session (`wordpress:fix-page-speed`). Use for "list my manual jobs", "what's waiting", "work the next job", "drain the queue", "claim job {id}", "release or skip job {id}", "start a FAQ job on {domain}", "start keyword discovery on {domains}", "start find keywords on {domain}", "start an assistant audit on {domain}", "work site health fix job {id}", "start a GMB audit on {domain}", "set up unattended runs", and any prompt that says "This is an unattended run".
---

# manual: work-jobs

A manual-mode job is a CADE task whose agent stages your agent writes instead of CADE's pipeline. CADE keeps the job, runs the checks and holds the review; you work it through cade-mcp. If any tool fails with "Pomerium identity", or cade-mcp's job tools are missing because it is waiting for a sign-in (the session lists it as needing authentication, or offers only its `authenticate` tool), tell the operator to sign in to cade-mcp again (`/mcp` in Claude Code, Settings → Connectors on claude.ai) and stop.

## Job types

| `task_type` | Stages you write | Skill | After your stages |
|---|---|---|---|
| `article` | `keyword`, `brief`, `outline`, `metadata`, `draft`, then `repair` when the fact check rejects a rewrite | `manual:article` (its `keyword` stage chooses a page of the topical map when the packet lists `planned_pages`) | CADE runs `media` and `rewrite` after `draft`, then `finish` and `publish` |
| `categorization` (the site profile) | `location`, `business_profile`, `categories`, `services`, `brand_voice`, `compliance` | `manual:site-profile` | CADE assembles `profile`; a person always approves it |
| `keyword_discovery` | `peers`, `keywords` | `manual:keywords` | CADE stores the topics as candidates |
| `find_keywords` | `proposal` | `manual:keywords` | A person keeps keywords in step 4 |
| `topical_map` | `gather`, `foundation`, `clusters`, `map` | `manual:topical-map` | A person approves the map, and CADE writes it as the domain's topical map. CADE runs no stage of it |
| `funnel_plan` | `survey`, `plan` | `manual:funnel-plan` | A person always approves the plan, and CADE writes it and makes the first pictures of each new page. CADE runs no stage of it |
| `funnel_page` | `draft` | `manual:funnel-pages` | A person always reviews the draft; CADE then runs `save` (no model), which saves the page to the site as a draft. A person publishes it, or you do with `funnel_page_publish` when a person asks. Never started from `jobs_start` |
| `page_changes` | `plan`, `fixes` | `manual:funnel-pages` | A person always chooses the changes, in the dashboard or the chat; the job ends after `fixes`, or after the plan when nothing was chosen. Each write goes to the job's own page through the domain's default WordPress connection. Never started from `jobs_start` |
| `recommendations` | `plan`, `fixes` | `manual:funnel-pages`, "Recommendations jobs" | As `page_changes`, for what the topical map or a map review recommends for one page; a person chooses in the Jobs drawer or the chat. A chosen redirect is made with `recommendation_redirect`, never `job_write`. A recommendation with a step left is Open again when the job ends. An article to place on the map (`place_article`, "Place an article" there) is a job of its own: a person approves your proposal on the Jobs board only, and the job writes nothing to the site. Never started from `jobs_start` |
| `map_review` | `findings`, `changes` | `manual:map-review` | A person picks the changes, in the chat or the dashboard; CADE then writes the chosen edits into the live articles at `save` and records the review. A chosen `revise_map` starts a topical map revision |
| `faq` | `answers` | `manual:faq` | CADE publishes the answer |
| `summary` | `summary` | `manual:summary` | CADE stores it and sends it to seo-service |
| `feedtext` | `feedtext` | `manual:feedtext` | CADE publishes the topical index |
| `assistant_audit` (Assistant audit) | `checks`, `plan`, `fixes` | `wordpress:seo-audit` (the `wordpress` plugin) | A person approves the plan, in the chat or the dashboard; the job ends after `fixes`, or after the plan when nothing was chosen |
| `site_health_fix` (Site health fixes) | `plan`, `fixes` | `wordpress:fix-site-health` (the `wordpress` plugin), its job section | CADE runs `audit` first: the Site health run of the last 24 hours, or a new crawl and audit. Then as an Assistant audit; the job also ends after `audit` when the run has nothing it is about |
| `pagespeed_fix` (PageSpeed fixes) | `plan`, `fixes` | `wordpress:fix-page-speed` (the `wordpress` plugin), "Fix inside a job" | CADE runs `audit` first: the PageSpeed run of the last 24 hours, or a new one. After `fixes`, CADE may run `retest` ("Test again"): a new test that measures the fixes and ends the job. It is CADE's, never worked by an agent; a job there reads `processing` and is watched. **Attended and by name only:** a person approves the plan in the chat and every batch of writes. Never worked as "the next job", in a batch or unattended |
| `gmb_audit` (GMB audit) | `checks`, `plan`, `fixes` | `wordpress:fix-gmb-audit` (the `wordpress` plugin) | As an Assistant audit, but CADE gathers the Google profile first, `site` items are written on WordPress, a chosen profile item the packet marks `assistant_writes` is written to Google with `profile_write`, and any other profile item stays a person's to-do list (`done_by_person` or `skipped`, never `done`). Staff only for now |
| `crawl`, `css_analysis` | none | none | CADE runs them; a CSS run that falls back to default styling waits for a person |

Your gated stages auto-approve by default when they pass their checks. A domain can switch that off, and then a person reviews each one; a topical map's `gather`, `foundation` and `clusters`, a funnel plan's `survey` and a map review's `findings` pass on their checks whatever the domain says. An Assistant audit's, Site health fix job's or GMB audit's plan is the exception, and so are a topical map's `map` and a map review's `changes`: each auto-approves only on a domain staff opted in, and never when an account's assistant worked it. A funnel plan's `plan`, a funnel page's `draft` and a page changes or recommendations job's `plan` never auto-approve: a person always approves them.

## Start jobs

`jobs_start(task_type, domains, confirm_count, options)` starts one job type on 1 to 100 domains. It is the only way to start a job on a manual domain: CADE answers the older routes (`domain_job` keywords, `summary_generate`) with 409 `MANUAL_DOMAIN` there.

- Before you call it, show the operator the task type, the domains and their count, and get a yes. `confirm_count` repeats that count.
- An article start on an automatic domain starts generation and spends the domain's quota.
- `task_type` is one of `article`, `crawl`, `categorization`, `css_analysis`, `faq`, `keyword_discovery`, `find_keywords`, `topical_map`, `funnel_plan`, `map_review`, `assistant_audit`, `site_health_fix`, `gmb_audit`, `pagespeed_fix`. Summary and feedtext jobs open on their own: summaries when seo-service asks for one, feedtext when a work group's articles are stored.
- `options` takes only the type's own keys:
  - `article`: `platform`, `strategy`, `keyword`;
  - `crawl`: `url`, one page of the domain;
  - `categorization`: `analyze_css`;
  - `faq`: `question_id`, else the next unanswered question;
  - `find_keywords`: none; the job waits for an agent at `proposal` on any domain. CADE counts the keywords it looks for from the package less the list. A start is `skipped` with `not_on_platform`, `keyword_list_locked`, `keyword_list_full`, `profile_not_confirmed`, `search_console_not_ready`, `platform_unreachable` or `open_job` (a find already open on the domain);
  - `topical_map`: none; any option answers 422. The job waits for an agent at `gather` on any domain, and the start locks the keyword list until the build ends. A start is `skipped` with `not_on_platform`, `profile_not_confirmed`, `search_console_not_ready`, `map_exists`, `keyword_list_not_confirmed`, `find_open`, `funnel_pages_not_ready` or `open_job`, and `refused` with `domain_not_found` or `keyword_list_not_confirmed`; `manual:topical-map` says what each means. `revise=true`, an argument of `jobs_start` and not an option, starts a revision of the map in force instead: `skipped` or `refused` with `no_map_to_revise` when there is none to revise, and with `revision_open` when a revision of the map is already open (the skip names that job's id: point the person at it, start no second one); cade-mcp refuses `revise` on any other type;
  - `funnel_plan`: none; any option answers 422. `jobs_start("funnel_plan", domains, confirm_count, extend=True)`, an argument and not an option, adds pages to the plan the domain has, for its keywords with no row in it: `skipped` with `no_plan_to_extend` or `no_new_keywords`; cade-mcp refuses `extend` on any other type. The job waits for an agent at `survey` on any domain. A start is `skipped` with `not_on_platform`, `profile_not_confirmed`, `no_map`, `keyword_list_not_confirmed`, `find_open`, `site_not_connected`, `not_crawled`, `plan_exists` or `open_job`, and `refused` with `domain_not_found`; `manual:funnel-plan` says what each means. A migrated domain in the new order plans its funnel pages before its topical map (keyword list, funnel plan, publish, crawl, map), so `no_map` is for a domain that builds the map first; read which from the answer or the packet, never guess;
  - `funnel_page`: not started here. It starts from its page in the dashboard ("Create page" or "Update page"), and `jobs_start` does not carry it; `manual:funnel-pages` works it;
  - `page_changes`: not started here. It starts from its page in the dashboard ("Update page" on a page the site already has, or "Suggest changes again" with a note), and `jobs_start` does not carry it; `manual:funnel-pages` works it;
  - `recommendations`: not started here. It is made when recommendations go on the Jobs board, by a person in the app or by CADE where that is switched on, and `jobs_start` does not carry it; `manual:funnel-pages` works it;
  - `map_review`: none; any option answers 422. Reviews open on the domain's schedule; a start by hand opens one early. The job waits for an agent at `findings` on any domain. A start is `skipped` with `not_enabled`, `not_on_platform`, `no_map`, `no_live_page`, `reviewed_recently` (one opened in the last 7 days) or `open_job`, and `refused` with `domain_not_found`; `manual:map-review` says what each means;
  - `assistant_audit`: `pages`, up to 9 addresses of the domain to check beside the home page;
  - `site_health_fix`: `checks`, up to 20 Site health check ids (`4.03`) to fix; none fixes every finding;
  - `pagespeed_fix`: `pages`, up to 9 addresses of the domain; the job is then about those pages only, and with none it is about the worst pages. Start one only as `wordpress:fix-page-speed` says, one domain at a time;
  - `gmb_audit`: `location`, the profile's place id (optional when the domain has one profile), and `keywords`, up to 5 searches that find its local rivals.

  A crawl, site profile or CSS start runs again on a domain that already had one.
- An Assistant audit waits for an assistant on any domain, manual or automatic, and never for a site profile. It is refused on a domain with no WordPress connection (`no_wordpress_connection`) and after 3 starts on the domain in a UTC day (`start_limit`).
- A Site health fix job does too, once CADE's `audit` stage has run (the job reads `processing` until then). It is refused as an Assistant audit is, with its own 3 a day, and also when the Site health audit is off for the domain (`not_enabled`) or a check id is unknown (`unknown_check`).
- A GMB audit needs no WordPress connection to start, and is one per location: a start for a location with an open audit is `skipped`. CADE gathers the profile first, so the job reads `queued` or `processing` and cannot be claimed until it waits at `checks`. It is refused after 3 starts on the domain in a UTC day (`start_limit`).
- It is refused when another operator has a migration open on one of the domains (an older connector says "is migrating"), naming them and what holds each. Leave those domains out. Use `force=true` only when the operator says the hand-over is agreed.
- It is refused too when a cutover stage nobody owns is running on one of them. Leave those domains out, and never send `force=true` for them. `force=true` covers the whole call, every domain in it: never send it while the refusal names a stage nobody owns; drop those domains first.

Report one line per domain with its `outcome`:

| `outcome` | Means |
|---|---|
| `created` | `job_id` is the new job |
| `blocked` | Created, but it waits until a person validates the site profile |
| `skipped` | `job_id` is the job of that type already open |
| `refused` | `reason` and `detail` say why; nothing was created |

## The queue

- `jobs_list()` lists the waiting jobs, the ones you may claim.
- `jobs_list(mine=true)` lists your leases, and `jobs_list(state=null)` lists jobs in every state.
- You can filter by `task_type`, `domain` or `stage`.
- `job_get(job_id)` reads one job as CADE has it now: its `job_status`, open `stage`, lease, `auto_cancel_at`, and each stage's status, approval and last findings, without outputs.

Show one table in the order CADE returns, which is the order `job_claim_next` takes jobs: pinned domains first, then site profile jobs, then the oldest due. Finished jobs come last, newest first. Columns: `id | type | domain | stage | job_status | scheduled_at | lease`. Mark a pinned domain (`pinned`) and an overdue job (`overdue`, more than a day past due).

## One job

1. **Claim.** Use `job_claim(job_id)` for a named job, or `job_claim_next()` for the next one you may claim in CADE's order (pinned domains, then site profile jobs, then the oldest due). "No job is waiting" means nothing is left: say so and stop. Before every `job_claim_next()`, pass over PageSpeed fixes jobs (below). A lease lasts 60 minutes, and claiming the same job again extends it. CADE refuses a claim with a 409; this list is for a claim made before you hold a job, and after a watcher's wake its table (see "Waiting for the person") says what to do instead:
   - `claimed`: another seat holds the job until the time CADE names. Take another job. Only when the operator asks you to take this job over, call `job_claim(job_id, take_over=true)`. It works on a waiting job only and is for admins: cade-mcp refuses it from anyone else and sends nothing. CADE moves the lease to you for 60 minutes, keeps the findings and rounds, and refuses the other seat's next submission.
   - `not_waiting`: the job is in review, running on CADE's side, or finished. Take another job. For a job the operator named, read `job_get(job_id)` instead. In an unattended run or a batch, report what it reads and stop. Otherwise: watch it when it reads `processing`, `queued`, `publishing` or `in_review`, do as the "Start" paragraph of "Waiting for the person" below says when it reads `needs_person`, claim it once more when it reads `open` or `fixing`, otherwise report what it reads.
   - `site_profile_not_validated`: a person must validate the domain's site profile first. Every job but the site profile waits for that. Take another job and name this one in the report.
   **Pass over PageSpeed fixes jobs.** They are worked by name, in an attended session, with a person answering at every batch of writes; and `job_claim_next()` takes no filter. So:
   - **A named job:** read `job_get(job_id)` first. When its `task_type` is `pagespeed_fix`: in an attended session that is not a batch, follow `wordpress:fix-page-speed`, which claims it. In an unattended run or a batch, don't claim it: say it waits for a person in a chat, and stop.
   - **The next job:** before every `job_claim_next()`, call `jobs_list(per_page=100)`, and the next pages until its total is covered. When no row's `task_type` is `pagespeed_fix`, call `job_claim_next()`.
   - When any row is one, don't call `job_claim_next()`. `job_claim(id)` the first row that is not a `pagespeed_fix`, has no live lease and whose `job_status` is not `blocked`. On any 409 take the next row. When every row refused, list once more and go through it again.
   - When nothing else can be claimed, say that only PageSpeed fixes jobs are waiting and that they wait for a person, and stop.
   - If `job_claim_next()` hands you a `pagespeed_fix` job all the same (it became claimable in between), `job_release` it at once and say so. Don't write its stages. In an attended run, then make this check again and claim another job; an unattended run ends there.
2. **Read the packet** in this order:
   - `notes`: a reviewer's instructions, newest first. They outrank everything else.
   - `findings` and `output`: the last round, when you resubmit.
   - `stage`: its `key`, its `checks` and its `output_schema`.
   - `approved`: every earlier stage's output. Build on it and never contradict it.
   - `context`: the site's facts and rules, and what this stage works from.
3. **Write** an output that matches `stage.output_schema` exactly; an unknown field is refused. Follow the skill the table above names for the job type. Then call `job_submit(job_id, stage.key, output)`.
4. **Act on `status`:**

| `status` | Do |
|---|---|
| `fixing` | Fix every finding. Each one names its `check`, its `field` and the fix. Then submit the whole output again |
| `auto_approved` | If `next_packet` is set, go back to step 2 with it. If it is `null`, CADE runs the next stage itself: watch the job (see "Waiting for the person"), or where you can't, the job is done for you |
| `approved` | An Assistant audit's, Site health fix job's, GMB audit's, page changes job's or recommendations job's plan, or a map review's changes, approved in the chat: as `auto_approved`. `next_packet` is `null` when nothing was chosen and the job ended, and always after a map review's changes, whose `save` CADE runs |
| `in_review` | A person reviews the stage and your lease is released. Watch the job, or where you can't, stop this job |
| `needs_person` | The stage's round cap is reached (3 by default). Report the open findings and the job's `auto_cancel_at` from `job_get`: CADE cancels the job on that date unless a person acts first. Then watch the job, or where you can't, stop |

   If `job_submit` answers 409 `not_claimed`, your lease ran out or an admin took the job over. Call `job_claim(job_id)` once: if it succeeds, submit again; if it answers `claimed`, stop this job and report that another seat holds it until the time CADE gives. The refusal never names that seat: `claimed_by` in `job_get(job_id)` does.

5. **Stuck.** If you can't finish a stage (the site's facts are too thin, no usable source exists, the packet contradicts itself), call `job_release(job_id)` and say why. A finding that says "a person skips it" means the job's article, question or work group is gone: release the job and report it. `job_skip(job_id, reason)` cancels the job and refunds its quota, and it can't be undone. Skip only when the operator asks, or when the job can never be done, for example when its topic is one the site avoids. A fix job (Site health, PageSpeed, an audit) has no quota to refund, and a skip does not give back one of its 3 starts a day. A PageSpeed fixes job: only when the operator asks.
6. **Report** what CADE says, not what the session remembers: call `job_get(job_id)` and give its `job_status` and `stage`, with `auto_cancel_at` when it is set.

## Waiting for the person

When a job leaves your hands, you can wait for it in the background and carry on as soon as it comes back, until it ends.

**When.** Only in an attended session that can run a shell command in the background (Bash with `run_in_background`, as in Claude Code), never in an unattended run or a batch. Start a watcher after:

- a job CADE is running first (`processing` or `queued`, as a Site health fix job's or PageSpeed fixes job's `audit`), whether you just started it or took it up by its id: the watcher ends when the job waits at a stage you write, ends, or CADE's stage fails;
- `in_review`;
- `needs_person`;
- `auto_approved` with `next_packet` `null`, while CADE runs its own stages (the job reads `processing`, or `publishing` at the end). When the stage you just submitted was the last one an agent writes, in any job type, add to the line you end on: "If nothing has come back in about ten minutes, ask me where the job is." Asked that, stop the watcher, call `job_get(job_id)` once and go by the statuses in the wake table's `"stalled":true` row.

Anywhere else (Claude desktop chat, claude.ai), stop there and tell the operator to come back with "pick up job {id}".

**Start.** Call `job_get(job_id)`; a read of the job made a moment ago in this turn serves. If it has no `watch`, stop as you would without a watcher. If it already reads `needs_person`, look at its open stage's `findings`. One whose `check` is `cade` (`system` for an account's assistant), or no stage or no finding at all: CADE could not finish; start no watcher, and report as the wake table's `"stalled":true` row says for a job still at `needs_person`. Any other finding, on a stage you write (it is at its round cap): a person decides, so watch with the waiting script below, which ends when the job stops needing a person. Any other finding, on a stage CADE runs (a CSS run that kept the default styling): report it, say a person decides on it in the dashboard and comes back with "pick up job {id}", and start no watcher; the watch already reads `"stalled":true` for it, so a watcher would end at once. Otherwise put its `watch.url` and `watch.token` into this script, run it with Bash and `run_in_background: true`, and end your turn after one line that says what you are watching and asks the operator not to pick this job up in another session meanwhile. The script checks the job every 15 seconds and exits on the first change that needs you: the job is yours, it ended, or it needs a person at a stage CADE runs (the answer's `"stalled":true`). A 429 just tries again. Any other 4xx ends it at once. A check with no usable answer (no connection, a 5xx, a page that isn't CADE's answer, no curl) tries again, up to 40 in a row (10 to 17 minutes), then ends it with `unreachable`.

```sh
u='<watch.url>'; t='<watch.token>'; n=0; c=0
while :; do
  r=$(curl -s -m 10 -w ' http=%{http_code}' -H "X-Job-Watch: $t" "$u")
  case "$r" in
    *'"turn":"agent"'*|*'"turn":"ended"'*|*'"stalled":true'*) printf '%s waited=%s\n' "$r" "$c"; exit 0;;
    *'"success":true'*) n=0; c=$((c+1));;
    *http=429) n=0;;
    *http=4[0-9][0-9]) printf '%s waited=%s\n' "$r" "$c"; exit 0;;
    *) n=$((n+1)); [ "$n" -ge 40 ] && { printf 'unreachable %s waited=%s\n' "$r" "$c"; exit 0; };;
  esac
  sleep 15
done
```

**The waiting script,** only for a job that already reads `needs_person` when you start to watch it: the script above with its second `case` line (`*'"success":true'*) n=0; c=$((c+1));;`) replaced by these two. It waits while the job needs a person, and ends as soon as it no longer does or CADE's own work stalls it (the first line's `"stalled":true`, which a stage at its round cap does not have at the start). The watch answer carries the job's `job_status`.

```sh
    *'"job_status":"needs_person"'*) n=0; c=$((c+1));;
    *'"success":true'*) printf '%s waited=%s\n' "$r" "$c"; exit 0;;
```

Every line a watcher prints ends with `waited=N`: the number of answers that kept it waiting before the one that ended it. `waited=0` means the job was already in that state when the watcher first got an answer: nothing changed while it watched. A stop below that says "on its first check" means `waited=0`; go by that number, never by a feeling for how long it ran.

Run one watcher per job, in one session. Before you start one, or claim the job for any reason but a watcher's wake (the operator says "pick up job {id}", say), stop any watcher still running for that job. Never poll `job_get` yourself.

**When it wakes you,** act on the line it printed:

| The line has | Do |
|---|---|
| `"turn":"agent"` | The job is yours again: a stage was approved and the next one is yours, or a reviewer left a note (`note_waiting` is true). Call `job_claim(job_id)` and go on from step 2 of "One job", notes first. If the claim answers 409 `claimed`, another seat holds the job: start a new watcher and say so; if that watcher wakes with `"turn":"agent"` on its first check and the claim is refused again, report it and stop. Any other refusal (`not_waiting`, `site_profile_not_validated`): report it and stop. Never take another job from a wake |
| `"turn":"ended"` | Report its `job_status`, and its `published_url` once published. Stop. **A PageSpeed fixes job (`pagespeed_fix`) whose stages include `retest`:** report as `wordpress:fix-page-speed`, "After the fixes", says in place of this row: it reads the test's before and after, or says why the fixes were not measured |
| `"stalled":true`, with neither `"turn"` above | The job needs a person because of CADE's own work. Call `job_get(job_id)` once and go by what it reads. Still `needs_person`: report its `stage`, that stage's `findings` (in `stages`: its last check's) and the job's `auto_cancel_at` (CADE cancels the job on that date unless a person acts). When a finding's `check` is `cade` (`system` for an account's assistant), or there is no stage or no finding, CADE could not finish (a fix job's `audit`, an article's `media` or `publish`, a job's completion after your last stage): say it failed, or with nothing to quote that CADE's step did not finish. Say a person acts on it in the dashboard, and that they come back with "pick up job {id}" once they have. Stop; start no watcher. With any other finding, the stage ended with something a person decides on (a CSS run that kept the default styling): report it as that, say they come back with "pick up job {id}", and stop; start no watcher. `processing`, `queued`, `publishing` or `in_review` (CADE or a reviewer has it): say what it reads, then a new watcher; if that one also ends with `"stalled":true` on its first check, report it and stop. `open` or `fixing`: claim, as the first row says. `published`, `skipped` or `failed`: as the `"turn":"ended"` row. Anything else: report it and stop. A skill that names its own steps for this wake (a fix job's failed `audit`) is followed in place of this row |
| `"success":true` with neither `"turn"` above and no `"stalled":true` (the waiting script's wake) | The job no longer needs a person. Call `job_get(job_id)` once and go by what it reads, by the statuses in the row above: while CADE or a reviewer has it, a new watcher with the full script. If it still reads `needs_person`, do not start the waiting script again: report it and stop; the operator comes back with "pick up job {id}" |
| `http=401` | The token's 24 hours are up. Call `job_get(job_id)` once and start a new watcher as "Start" above says, which chooses the script again. If that one also ends with `http=401` on its first check, report it and stop |
| `http=404` | The job is gone. Report it and stop |
| Any other `http=4xx` | The watch was refused, for example by a firewall. Tell the operator, and stop as you would without a watcher: they come back with "pick up job {id}" |
| Starts with `unreachable` | The watcher got no usable answer for 10 to 17 minutes: no network from this session, a sandbox that blocks it, server errors, or no curl. Tell the operator the job can't be watched from here, and stop as you would without a watcher: they come back with "pick up job {id}" |

**Stop** the watcher's background task when the operator says stop. It also ends with the conversation.

## A batch

For "work 5 jobs" or "drain the queue", give each job a fresh context: in Claude Code, run each job in its own sub-agent, one claimed job and its stages per sub-agent (each claims as "One job" step 1 says, passing over PageSpeed fixes jobs). Elsewhere, work one job per conversation. A long conversation re-reads every earlier job on each call.

A batch never watches. Give each sub-agent "Work the next manual-mode job. This is one job of a batch: don't watch it." so it ends where its job leaves its hands.

Stop at the number asked for, when nothing is waiting, or when a sub-agent reports that only PageSpeed fixes jobs (or nothing it could claim) are left. A PageSpeed fixes job that was passed over or released is not one of the jobs asked for: name it in the report as waiting for a person. Report one line per job from `job_get` (id, type, domain, stage, `job_status`), then list every job that needs a person with its `auto_cancel_at`.

## Unattended runs

A run is unattended when its prompt says "This is an unattended run". Nobody is there to answer, so:

- Never ask a question. Where this skill says to ask the operator or get a yes, the answer is no.
- Work one job per session: one claimed job (step 1 of "One job", with its pass-over check), then that job's stages until it leaves your hands (`in_review`, `needs_person`, `auto_approved` with no `next_packet`, or a release). Never claim a second job. In a batch, each sub-agent is one session, and it sees only the prompt you give it: give each one "Work the next manual-mode job. This is an unattended run." so it keeps these rules and ends with its own `RESULT` line.
- Never start, skip, force or take over a job. Those wait for a person.
- In an Assistant audit, a Site health fix job, a GMB audit, a page changes job, a recommendations job or a map review, never send `chat_approval`: nobody chose in a chat. A plan or a review's changes that land `in_review` end the session with its `RESULT` line.
- Send a site write only as `job_write` for the claimed Assistant audit, Site health fix job, GMB audit, page changes job or recommendations job. No other write: make no redirect with `recommendation_redirect`. Give a chosen redirect `done_by_person`, with this step in `reason`: "Set up a permanent redirect (301) from {old} to {new}". For a merge with a chosen change that is not `done`, the step is the one `manual:funnel-pages` gives: move the content first. When that change was `skipped` because the page is locked, give the redirect `skipped` too, with the same reason. The customer reads `reason` too, so name no tool in it. In your final message, above the `RESULT` line, name each redirect left: "Set up the redirect of recommendation {id} on {domain}".
- Never watch a job. When it leaves your hands, write the `RESULT` line and end: a later session claims it once it is back in the queue.
- When you are stuck (step 5), call `job_release(job_id)` and write one line saying why just above the `RESULT` line. `job_release` takes no reason, so that line is the only record of it.
- Make the last line of your final message one of these, in plain text with no formatting:
  - `RESULT job=<id> type=<task_type> domain=<domain> stage=<stage> status=<job_status>` once the job has left your hands, filled from a fresh `job_get(job_id)` (`-` when `stage` is null).
  - `RESULT none` when `job_claim_next` answers "No job is waiting", or when only PageSpeed fixes jobs (or jobs you can't claim) are waiting.
  - A `pagespeed_fix` job you were handed and released: the `RESULT job=…` line above, with one line over it saying it was passed over.
  - `RESULT stop reason=identity` when cade-mcp doesn't let you in: a "Pomerium identity" error, a request to sign in, a 401 or a 403, or its job tools missing because it is waiting for a sign-in (the session lists it as needing authentication, or offers only its `authenticate` tool). A lapsed sign-in shows up that way, and so can a cade-mcp that can't be reached; count it as identity, not error. Don't try to sign in. Stop at once.
  - `RESULT stop reason=error` when a tool fails in a way you can't work around: a CADE or cade-mcp call that times out or fails on the server's side, or one job tool missing while the others are there. Release a job you hold first.

Setting up the runs (the loop, its permissions, reading the `RESULT` lines) is in [unattended.md](unattended.md), for operators. CADE never starts a run.

## Never

- Submit for a job you haven't claimed, or work a job after `in_review` or `needs_person` before it comes back to you: its watcher wakes you with `"turn":"agent"`, or the operator says "pick up job {id}".
- Poll `job_get` in a loop, run two watchers on one job, or watch in an unattended run or a batch.
- Change a value CADE supplied: `context.fixed_keyword`, an image `slot`, a FAQ `question_id`, a candidate site's `url`.
- Skip or release a job to make the queue look shorter.
- Start jobs the operator didn't ask for, or take over a job the operator didn't name.
