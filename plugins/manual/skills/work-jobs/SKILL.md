---
name: work-jobs
description: Work CADE manual-mode jobs through the cade-mcp job tools - list the queue, claim a named job or the next one, follow its packet stage by stage, submit, fix findings, release or skip. Use for "list my manual jobs", "what's waiting", "work the next job", "work 5 jobs", "drain the queue", "claim job {id}", "pick up job {id} after the reviewer's note", "release job {id}", "skip job {id}". How to write an article's stages is manual:article; choosing a keyword is manual:keywords.
---

# manual: work-jobs

A manual-mode job is a CADE task (today: an article) whose stages your agent writes instead of CADE's pipeline. CADE keeps the job, runs the checks and holds the review; you work it through cade-mcp. If any tool fails with "Pomerium identity", tell the operator to reconnect the cade-mcp connector (Settings → Connectors) and stop.

## The queue

- `jobs_list()` lists the waiting jobs, the ones you may claim.
- `jobs_list(mine=true)` lists your leases, and `jobs_list(state=null)` lists jobs in every state.
- You can filter by `domain` or `stage`.

Show one table, overdue first (`scheduled_at` in the past): `id | domain | stage | scheduled_at | lease`.

## One job

1. **Claim.** Use `job_claim(job_id)` for a named job, or `job_claim_next()` for the oldest one you may claim. "No job is waiting" means nothing is left: say so and stop. A lease lasts 60 minutes, and claiming the same job again extends it. CADE refuses a claim with a 409:
   - `claimed`: another seat holds the job until the time CADE names. Take another job.
   - `not_waiting`: the job is in review, running on CADE's side, or finished. Take another job.
   - `site_profile_not_validated`: a person must validate the site profile first. Take another job and name this one in the report.
2. **Read the packet** in this order:
   - `notes`: a reviewer's instructions, newest first. They outrank everything else.
   - `findings` and `output`: the last round, when you resubmit.
   - `stage`: its `key`, its `checks` and its `output_schema`.
   - `approved`: every earlier stage's output. Build on it and never contradict it.
   - `context`: the site's facts and rules, and the lists this stage chooses from.
3. **Write** an output that matches `stage.output_schema` exactly; an unknown field is refused. For an article, follow `manual:article`. Then call `job_submit(job_id, stage.key, output)`.
4. **Act on `status`:**

| `status` | Do |
|---|---|
| `fixing` | Fix every finding. Each one names its `check`, its `field` and the fix. Then submit the whole output again |
| `auto_approved` | If `next_packet` is set, go back to step 2 with it. If it is `null`, CADE runs the next stage itself and the job is done for you |
| `in_review` | A person reviews the stage and your lease is released. Stop this job |
| `needs_person` | The stage's round cap is reached (3 by default). Stop and report the open findings |

5. **Stuck.** If you can't finish a stage (the site's facts are too thin, no usable source exists, the packet contradicts itself), call `job_release(job_id)` and say why. `job_skip(job_id, reason)` cancels the job and refunds its quota, and it can't be undone. Skip only when the operator asks, or when the job can never be done, for example when its topic is one the site avoids.

## A batch

For "work 5 jobs" or "drain the queue", give each job a fresh context: in Claude Code, run each job in its own sub-agent, one `job_claim_next` and its stages per sub-agent. Elsewhere, work one job per conversation. A long conversation re-reads every earlier job on each call.

Stop at the number asked for, or when nothing is waiting. Report one line per job (id, domain, the stage reached, the last status), then list every job that needs a person.

## Never

- Submit for a job you haven't claimed, or keep working a job after `in_review` or `needs_person`.
- Change a value CADE supplied: `context.fixed_keyword`, an image `slot`.
- Skip or release a job to make the queue look shorter.
