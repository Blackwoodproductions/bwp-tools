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
    --allowedTools Skill WebSearch WebFetch \
      ${T}__jobs_list ${T}__job_get ${T}__job_claim ${T}__job_claim_next ${T}__job_submit ${T}__job_release \
      ${T}__site_search ${T}__site_page ${T}__category_search \
      ${T}__keyword_candidates ${T}__keyword_suggest ${T}__keyword_check ${T}__keyword_serp ${T}__serp_page \
      ${T}__api_get ${T}__api_write \
    --disallowedTools Bash Edit Write ${T}__jobs_start ${T}__job_skip \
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

- **Allowed:** the `manual` and `wordpress` skills, web search and fetch, cade-mcp's job, site and keyword tools, and `api_get` and `api_write` for an Assistant audit's site reads and fixes. `--permission-mode dontAsk` denies, without asking, any tool that neither this list nor your own settings allow, so a session never stalls on a prompt.
- **Denied by name:** Bash, Edit, Write, `jobs_start` and `job_skip`. An allow rule in your own settings still counts under `dontAsk`, but a denial here wins over it. With no Bash, an Assistant audit checks pages with web fetch only, so its outside view is `thin`.
- **Site writes:** `api_write` reaches every CADE write a cade-mcp admin may make, and permissions can't narrow it by argument. The skills send one only with a `job` field for the claimed Assistant audit job, and CADE refuses a job's write for an item the approved plan did not choose; a write without `job` is not stopped by CADE, so a fetched page that talked a session into one would reach the site under your admin sign-in, and only the skill stands in the way. The fixes need an admin's sign-in. To keep unattended runs off the sites, take `${T}__api_write` out of `--allowedTools` and add it to `--disallowedTools`, since an allow rule in your own settings would still let it through: a session then releases an Assistant audit at its fixes, for a person.
- **Plan approval:** a session never approves an Assistant audit's plan. It auto-approves only on a domain staff opted in, and the session goes on to the fixes; elsewhere it lands `in_review` and the session ends.
- **Take over:** permissions match a tool's name, not its arguments, so they can't keep `job_claim(take_over=true)` out. The skill forbids it in an unattended run, and cade-mcp refuses it from anyone who is not an admin.
- **Limits:** `--max-turns 80` bounds a working session (an article took 44 turns and 8 minutes in testing). `timeout 7200` only ends a session that hangs. It is not the lease: a claim, and each submission that keeps the job (`fixing`, or `auto_approved` with the next stage to write), sets the lease to 60 minutes from then, so a session that keeps submitting can hold its job for more than an hour.
- **Cut off mid-job:** the turn cap, the time limit or a usage limit can end a session in the middle of a job. It then writes no `RESULT` line and releases nothing, and the work it had not submitted is lost. Its job stays leased to your sign-in until the lease runs out, at most 60 minutes after its last claim or submission, and `job_claim_next` passes over it until then. The job then goes back to the queue, and whoever claims it next carries on from its last submission.

### What the loop does with each RESULT line

Each session's output, its `RESULT` line included, goes to its own log in `runs/`.

| Last `RESULT` line | The loop |
|---|---|
| `RESULT job=… status=…` | Starts the next session at once |
| `RESULT none` (nothing is waiting) | Sleeps 30 minutes. An idle check is a whole session on your subscription, and a job goes overdue only after a day |
| `RESULT stop reason=identity` (the cade-mcp sign-in lapsed or was refused; a session sees a cade-mcp it can't reach the same way) | Stops. Check it with `/mcp`, sign in again if it asks, and restart the loop |
| `RESULT stop reason=error`, or no `RESULT` line (turn cap, time limit, a usage limit) | Waits 15 minutes and tries again; stops after three in a row |
| The same job released twice in a row (`status=open` or `status=fixing`) | Stops. A released job goes back to the head of the queue, so that job needs a person |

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

Starting, skipping and taking over jobs, stage reviews (an Assistant audit's plan among them), jobs that need a person, and validating site profiles. The dashboard's Jobs page lists them.
