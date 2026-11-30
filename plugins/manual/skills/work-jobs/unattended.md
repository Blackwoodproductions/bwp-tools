# Unattended runs

An unattended run works manual-mode jobs with nobody watching. Your own Claude, on your own subscription, claims the next job, works its stages, reports one `RESULT` line and stops. CADE never starts a run and never holds your Claude sign-in: the run lives in your Claude account and on your machine.

Two ways to run one:

| | A loop on an always-on machine | Cloud scheduled tasks |
|---|---|---|
| How | A shell loop runs `claude -p`, one session per job | A scheduled run in your Claude account, on Anthropic's side |
| Limit | Your plan's usage limits | Your plan's usage limits, plus a daily cap on runs |
| Tried | Single sessions with these flags, in testing | Not yet |

Use the loop. Which one a seat uses for good is not settled: that waits on a full-day trial of one seat and on the choice of plan.

## The loop

### Set it up once

1. On a machine that stays on, install Claude Code and the plugin for your user:

   ```bash
   claude plugin marketplace add Blackwoodproductions/bwp-tools
   claude plugin install manual@bwp-tools --scope user
   ```

2. Make an empty folder for the runs and start `claude` in it. Run `/mcp`, pick `plugin:manual:cade-mcp`, choose **Authenticate** and sign in with your company Google account. Each `claude -p` session reuses that sign-in.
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

- **Allowed:** the `manual` skills, web search and fetch, and cade-mcp's job, site and keyword tools. `--permission-mode dontAsk` denies, without asking, any tool that neither this list nor your own settings allow, so a session never stalls on a prompt.
- **Denied by name:** Bash, Edit, Write, `jobs_start` and `job_skip`. An allow rule in your own settings still counts under `dontAsk`, but a denial here wins over it.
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
| `processing`, `publishing`, `published` | CADE runs the rest |
| `in_review` | A person reviews a stage; the job comes back to the queue once approved |
| `needs_person` | A person must act. CADE cancels the job on its `auto_cancel_at` date if nobody does |
| `open`, `fixing` | The agent released it; the line above `RESULT` in the log says why |
| Anything else (`working`, `blocked`, `skipped`, `failed`) | Unexpected at the end of a session; read its log |

## Cloud scheduled tasks

A cloud scheduled task runs a prompt on a schedule on Anthropic's side. A run needs cade-mcp as a connector (the URL in this plugin's `.mcp.json`) and the `manual` plugin; how a cloud run gets both, and keeps the cade-mcp sign-in, is not verified yet.

- Runs are capped per day. The reported caps (15 a day on Max, 25 on Team) are unofficial.
- One job per run can't keep pace under such a cap, so a cloud run works a small batch, one sub-agent per job: "Work 5 manual-mode jobs, one sub-agent per job. This is an unattended run." The skill has the run give each sub-agent "This is an unattended run." too, so each one keeps the unattended rules and ends with its own `RESULT` line.
- The loop's `--disallowedTools` doesn't reach a cloud run, so only the skill keeps `jobs_start` and `job_skip` out of it.

## Usage

- Every session spends your own subscription, the idle ones included.
- Headless use (`claude -p`) may draw on a usage pool separate from interactive use. One report says so; it is not verified.
- When a usage limit stops a session, it ends with no `RESULT` line, and the loop waits and tries again as above.

## What stays with a person

Starting, skipping and taking over jobs, stage reviews, jobs that need a person, and validating site profiles. The dashboard's Jobs page lists them.
