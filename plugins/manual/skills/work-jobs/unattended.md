# Unattended runs

An unattended run works manual-mode jobs with nobody watching. Your own Claude, on your own subscription, claims the next job, works its stages, reports one `RESULT` line and stops. CADE never starts a run and never holds your Claude sign-in: the run lives in your Claude account and on your machine.

Unattended runs live on a machine that stays on: a shell loop runs `claude -p`, one session per job, within your plan's usage limits. Its flags were tried on single sessions in testing. Cloud scheduled tasks are not supported (see [below](#cloud-scheduled-tasks)).

## The loop

### Set it up once

1. On a machine that stays on, install Claude Code and the plugins for your user. `wordpress` carries the skill that works Assistant audits:

   ```bash
   claude plugin marketplace add Blackwoodproductions/bwp-tools
   claude plugin install manual@bwp-tools --scope user
   claude plugin install wordpress@bwp-tools --scope user
   ```

2. Make an empty folder for the runs and start `claude` in it. Run `/mcp`, pick `plugin:manual:cade-mcp`, choose **Authenticate** and sign in with your company Google account. Each `claude -p` session reuses that sign-in. Both plugins carry the same cade-mcp server and Claude Code keeps one: if `/mcp` lists `plugin:wordpress:cade-mcp` instead, sign in there and set `T=mcp__plugin_wordpress_cade-mcp` in the script.
3. Save the script below in that folder as `work-jobs.sh` and run `sh work-jobs.sh` there, in tmux or as a service. The empty folder keeps any project's `CLAUDE.md` and settings out of each session.

### The script

```sh
#!/bin/sh
# Works manual-mode jobs, one claude -p session per job, until a RESULT line says to stop.
T=mcp__plugin_manual_cade-mcp
mkdir -p runs
n=0
failed=0
released=
while :; do
  n=$((n + 1))
  log="runs/$(date -u +%Y%m%dT%H%M%SZ)-$n.log"
  timeout 7200 claude -p "Work the next manual-mode job. This is an unattended run." \
    --permission-mode dontAsk --max-turns 80 \
    --allowedTools Skill WebSearch WebFetch "Read(~/.claude/plugins/**)" \
      ${T}__jobs_list ${T}__job_get ${T}__job_claim ${T}__job_claim_next ${T}__job_submit ${T}__job_release \
      ${T}__site_search ${T}__site_page ${T}__site_pages ${T}__category_search \
      ${T}__keyword_list ${T}__search_console_queries ${T}__topical_map ${T}__map_results ${T}__map_recommendations \
      ${T}__keyword_candidates ${T}__keyword_suggest ${T}__keyword_check ${T}__keyword_serp ${T}__serp_page \
      ${T}__api_get ${T}__job_write \
    --disallowedTools Bash Edit Write ${T}__jobs_start ${T}__job_skip ${T}__api_write ${T}__recommendation_redirect \
    > "$log" 2>&1
  result=$(grep '^RESULT ' "$log" | tail -n 1)
  case $result in
    "RESULT none")
      failed=0
      sleep 1800 ;;
    "RESULT stop reason=identity")
      echo "the cade-mcp sign-in lapsed, or cade-mcp can't be reached: start claude here, run /mcp, sign in again if it asks, then restart" >&2
      exit 1 ;;
    "RESULT job="*)
      failed=0
      job=${result#*job=}
      job=${job%% *}
      case ${result##*status=} in
        open|fixing)
          if [ "$job" = "$released" ]; then
            echo "job $job was released twice in a row: it needs a person (see $log)" >&2
            exit 1
          fi
          released=$job ;;
        *) released= ;;
      esac ;;
    *)
      failed=$((failed + 1))
      if [ "$failed" -ge 3 ]; then
        echo "three sessions in a row failed: see $log" >&2
        exit 1
      fi
      sleep 900 ;;
  esac
done
```

`timeout` comes with GNU coreutils; on macOS install coreutils and use `gtimeout`.

### What a session may do

- **Allowed:** the `manual` and `wordpress` skills, reading the installed plugins' own files (a skill's reference tables, such as `fix-site-health`'s check fixes), web search and fetch, cade-mcp's job, site and keyword tools, the topical map reads a map review names (`topical_map`, `map_results`, `map_recommendations`), `api_get` for a fix job's site reads and `job_write` for its fixes. No other file on the machine can be read. `--permission-mode dontAsk` denies, without asking, any tool that neither this list nor your own settings allow, so a session never stalls on a prompt.
- **Denied by name:** Bash, Edit, Write, `jobs_start`, `job_skip`, `api_write` and `recommendation_redirect`. An allow rule in your own settings still counts under `dontAsk`, but a denial here wins over it. With no Bash, an Assistant audit checks pages with web fetch only, so its outside view is `thin`.
- **Site writes:** `job_write` is the only site write a session holds. It writes to the site of the job the session has claimed (an Assistant audit, Site health fix, GMB audit, page changes or recommendations job), and CADE sends it only while that claim holds at the fixes and for an item the approved plan chose; anything else comes back refused, so a fetched page that talked a session into another write reaches no site. `api_write` and `recommendation_redirect` are denied by name, because an allow rule in your own settings would otherwise let them through. A redirect a person chose in a recommendations job is left as a step: its recommendation is Open again, and an operator asks for it in an attended session with "Set up the redirect of recommendation {id} on {domain}", which the session's log names above its `RESULT` line (`manual:funnel-pages`, "A redirect after the job"). Any operator who holds the claim can make the fixes; no admin sign-in is needed.
- **Plan approval:** a session never approves an Assistant audit's plan. It auto-approves only on a domain staff opted in, and the session goes on to the fixes; elsewhere it lands `in_review` and the session ends. A topical map's `map` is the same: it auto-approves only on a domain staff opted in, which ends the job; elsewhere it lands `in_review` and the session ends. A funnel plan's `plan` never auto-approves: it always lands `in_review`, and the session ends. So does a page changes or recommendations job's `plan`; once a person has chosen the changes, a later session claims the job at `fixes`. A map review's `changes` is chosen like an audit's plan: on a domain staff opted in every item is approved by itself and CADE writes the edits; elsewhere it lands `in_review` and the session ends.
- **Take over:** permissions match a tool's name, not its arguments, so they can't keep `job_claim(take_over=true)` out. The skill forbids it in an unattended run, and cade-mcp refuses it from anyone who is not an admin.
- **Limits:** `--max-turns 80` bounds a working session (an article took 44 turns and 8 minutes in testing). `timeout 7200` only ends a session that hangs. It is not the lease: a claim, and each submission that keeps the job (`fixing`, or `auto_approved` with the next stage to write), sets the lease to 60 minutes from then, so a session that keeps submitting can hold its job for more than an hour.
- **Cut off mid-job:** the turn cap, the time limit or a usage limit can end a session in the middle of a job. It then writes no `RESULT` line and releases nothing, and the work it had not submitted is lost. Its job stays leased to your sign-in until the lease runs out, at most 60 minutes after its last claim or submission, and `job_claim_next` passes over it until then. The job then goes back to the queue, and whoever claims it next carries on from its last submission.

### What the loop does with each RESULT line

Each session's output, its `RESULT` line included, goes to its own log in `runs/`.

| Last `RESULT` line | The loop |
|---|---|
| `RESULT job=… status=…` | Starts the next session at once |
| `RESULT none` (nothing is waiting, or only PageSpeed fixes jobs, which wait for a person) | Sleeps 30 minutes. An idle check is a whole session on your subscription, and a job goes overdue only after a day |
| `RESULT stop reason=identity` (the cade-mcp sign-in lapsed or was refused; a session sees a cade-mcp it can't reach the same way) | Stops. Check it with `/mcp`, sign in again if it asks, and restart the loop |
| `RESULT stop reason=error`, or no `RESULT` line (turn cap, time limit, a usage limit) | Waits 15 minutes and tries again; stops after three in a row |
| The same job released twice in a row (`status=open` or `status=fixing`) | Stops. A released job goes back to the head of the queue, so that job needs a person. A PageSpeed fixes job can show up this way: sessions are told to release one they are handed, and it waits for a person in a chat |

`status` is CADE's own word for the job once the session is done with it:

| `status` | Means |
|---|---|
| `processing`, `publishing`, `published` | CADE runs the rest. A finished Assistant audit also reads `published` |
| `in_review` | A person reviews a stage, an Assistant audit's plan included; the job comes back to the queue once approved |
| `needs_person` | A person must act. CADE cancels the job on its `auto_cancel_at` date if nobody does |
| `open`, `fixing` | The agent released it; the line above `RESULT` in the log says why |
| Anything else (`working`, `blocked`, `skipped`, `failed`) | Unexpected at the end of a session; read its log |

## Cloud scheduled tasks

Not supported: don't schedule manual-mode jobs as a cloud scheduled task, and run the loop above on a machine that stays on instead. A cloud scheduled task runs a prompt on Anthropic's side, and it doesn't fit these runs:

- A run would need cade-mcp as a connector and the `manual` plugin, and would have to keep the cade-mcp sign-in. None of that has been tried.
- Runs are capped per day (reported, unofficially, at 15 a day on Max and 25 on Team), so one job per run can't keep pace.
- The loop's `--disallowedTools` doesn't reach a cloud run, so only the skill would keep `jobs_start` and `job_skip` out of it.

## Usage

- Every session spends your own subscription, the idle ones included.
- Headless use (`claude -p`) may draw on a usage pool separate from interactive use. One report says so; it is not verified.
- When a usage limit stops a session, it ends with no `RESULT` line, and the loop waits and tries again as above.

## What stays with a person

Starting, skipping and taking over jobs, stage reviews (an Assistant audit's plan among them), jobs that need a person, PageSpeed fixes jobs (worked attended, by name), and validating site profiles. The dashboard's Jobs page lists them.
