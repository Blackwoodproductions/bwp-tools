# Audit and fix a WordPress site

An Assistant audit is a CADE job that Claude works on a domain's WordPress site. It finds what keeps pages out of
Google and who causes it, reads what the site's SEO plugin holds, and proposes one plan of changes, each with its
current and new value. A person approves the items they want; Claude then makes only those, reads each one back and
records it with the job. The `wordpress` plugin's `seo-audit` skill writes the job's stages.

The job is separate from Site health. It starts no crawl, reads no Site health run and fixes no Site health finding:
for those, ask "fix the site health of example-plumbing.com" (the `fix-site-health` skill). How the skills handle
Yoast SEO, Rank Math and All in One SEO, and how they decide whether a plugin, theme, setting or firewall blocks
indexing, is in [SEO plugins and indexing blockers](seo-plugins-and-indexing-blockers.md).

## Before you start

**Install or update the plugins.** You need `wordpress` 0.11.0 or later. `manual` 0.6.0 or later adds watching a job
while it waits for the dashboard, and unattended runs.

Claude Code:

```bash
claude plugin marketplace add Blackwoodproductions/bwp-tools   # first time only
claude plugin install wordpress@bwp-tools                       # first time only
claude plugin install manual@bwp-tools                          # optional
```

To update an existing install, run `/plugin marketplace update bwp-tools` and then `/reload-plugins`. In Claude
Desktop or Cowork: Customize → Plugins → the bwp-tools marketplace → **Update**, then install or enable `wordpress`.

**Sign in to cade-mcp** with your `@blackwoodproductions.com` Google account: `/mcp` → cade-mcp → **Authenticate** in
Claude Code, or Customize → Connectors → **Connect** in Desktop.

**Know what you may do.**

| You are | You can |
|---|---|
| Any signed-in operator | Start an audit, have Claude run the checks and the plan, approve the plan in the chat, and have Claude make the approved changes while you hold the job (`job_write`) |
| A cade-mcp admin (your email in `CADE_MCP_ADMINS`) | Also turn on automatic plan approval for a domain, and change the site outside a job |

**Check the site.** The domain needs a WordPress connection in CADE; without one the start is refused. What Claude
can check and change depends on the site's SEO Toolkit plugin (cade-seo) and on the connection's access level:

| Needs | For |
|---|---|
| cade-seo 0.18.0 or later | Clearing page caches through the site's cache plugins |
| cade-seo 0.19.0 or later | The SEO plugin's fields and settings, the inside indexing check, unticking "Discourage search engines" |
| Access level `full` (the default) | The inside indexing check, which sits with plugins and themes. Every level opens SEO fields, SEO settings, WordPress settings and the cache |

On an older plugin those routes answer `409 PLUGIN_ROUTE_MISSING`. Claude then works with what answers and says
which view is missing; ask "update the plugin on example-plumbing.com" (an admin write) and start a new audit.

## Start it

In a chat, ask in plain words or call the skill by name. Name any pages you want checked beside the home page:

```
audit example-plumbing.com
run an SEO audit on example-plumbing.com, including /services/ and /contact-us/
/wordpress:seo-audit example-plumbing.com
```

Claude first looks for an audit already open on the domain and works that one. Otherwise it asks before it starts a
new one.

An audit started in the dashboard (Jobs, or Audit Tools → Assistant audit) waits for an assistant. Tell Claude
"work assistant audit job {id}" to pick it up.

| Limit | Value |
|---|---|
| Open audits per domain | 1 |
| Starts per domain | 3 per UTC day |
| Pages checked | 10: the home page, the pages you named (up to 9), then the newest page of each public post type |

The job runs on any domain with a WordPress connection, manual or automatic, and does not wait for a site profile.

## What happens

```mermaid
sequenceDiagram
    participant You
    participant Claude as Claude (seo-audit)
    participant CADE
    participant Site as WordPress site
    You->>Claude: audit example-plumbing.com
    Claude->>CADE: start the job after your yes, then claim it
    Claude->>Site: indexing check and SEO plugin read, reads only
    Claude->>CADE: submit checks
    Claude->>You: the plan, blockers first
    You->>Claude: the items to make, here or in the dashboard
    Claude->>CADE: submit the plan with your choice
    Claude->>Site: each chosen change, with the job named
    Claude->>Site: read each change back
    Claude->>CADE: submit fixes
    Claude->>You: every change with its before and after
```

*One run. The site is written to only after the plan's approval, and only for the items chosen.*

1. **Checks.** Claude checks up to 10 pages from outside, the way a visitor and a crawler get them (a paced local
   script in Claude Code; elsewhere Claude fetches the pages itself and marks the view as thinner), and from inside,
   through the site plugin's diagnostics, which name the plugin, theme or setting behind each noindex. Each page gets
   a verdict (indexable, blocked, unknown) and a confidence (confirmed, likely, unproven). Claude also reads the SEO
   plugin's site-wide settings and each page's title, description, canonical and robots. Nothing is written.
2. **Plan.** One list of changes, each with its current and new value: indexing blockers first, then page SEO
   fields, then site-wide SEO settings. A page change behind a blocker is **held**: it waits until the blocker is
   cleared, because a title does nothing on a page Google may not index. What Claude cannot change (a firewall, a
   robots.txt file, a maintenance plugin, a second SEO plugin) is listed for a person with step-by-step
   instructions, and an unproven verdict comes with the Search Console check to make.
3. **Approval.** Claude shows the plan and asks how you approve it:
   - **In the chat:** name the items, a group ("the blockers"), all, or none. None means the report only: the job
     ends there.
   - **In the dashboard:** tick the items in Jobs, or Audit Tools → Assistant audit, and approve. An item's new value
     can be edited there first. Claude watches the job in Claude Code and carries on once you approve; elsewhere,
     come back with "work assistant audit job {id}".
   - **Automatically:** only on a domain staff opted in. CADE then chooses every blocker and page field, never a
     site-wide setting, a change that hides pages from search, or a page's noindex. Claude tells you before it
     submits.
4. **Fixes.** Claude makes each chosen change through the `seo-fields`, `manage` and `clear-cache` skills, blockers
   first, without asking again: the approval is the yes. Each write names the job and the item, and CADE refuses any
   write for an item that was not chosen. After a blocker is cleared, Claude checks one page it blocked again. A held
   change goes ahead only once every chosen blocker on its page is clear; if you chose a held change without its
   blocker, Claude makes it and says it will not show in Google until the blocker is gone. The whole site's cache is
   cleared once, only after a site-wide change that pages still do not show.
5. **Report.** Every change, page by page, with its before and after (the before value is the undo), what failed or
   was skipped and why, what needs a person, and the Search Console checks. The job's record keeps the approval, who
   gave it and where, and every write. A finished audit's job status reads `published`.

## Turn on automatic approval for a domain

Plan approval is off by default. A cade-mcp admin opts a domain in by listing `plan` for `assistant_audit` in the
domain's auto-approve setting:

```
api_write("PATCH", "/domains/example-plumbing.com/management", confirm_path="/domains/example-plumbing.com/management",
          body={"stage_auto_approve": {"assistant_audit": ["plan"]}})
```

An empty list (`[]`) turns it off again. A plan that a customer's or reseller's assistant worked always waits for a
person, whatever the setting.

## A short example

> **You:** audit example-plumbing.com
>
> **Claude:** No audit is open on example-plumbing.com. Start an Assistant audit there, checking the home page and
> the newest page of each post type?
>
> **You:** yes
>
> **Claude:** *(after the checks)* Every page tells Google not to index it: WordPress's "Discourage search engines"
> is ticked (confirmed from outside and inside). The plan:
>
> | id | group | page | field | now | new | held by |
> |---|---|---|---|---|---|---|
> | b1 | blocker | whole site | `blog_public` | 0 | 1 | |
> | f1 | seo_field | /services/ | `title` | Services - Example Plumbing - Example Plumbing | Drain and Pipe Repair in Springfield \| Example Plumbing | b1 |
> | s1 | setting | whole site | `separator` | - | \| | |
>
> Which items should I make? Or approve it in the dashboard and I'll watch.
>
> **You:** b1 and f1
>
> **Claude:** *(after the fixes)* b1 done, and the recheck of /services/ is clear. f1 done and read back. s1 was not
> chosen. Undo: `blog_public` back to 0, and the title back to "Services - Example Plumbing - Example Plumbing".

## Unattended runs

The `manual` plugin's [unattended runs](https://github.com/Blackwoodproductions/bwp-tools/blob/main/plugins/manual/skills/work-jobs/unattended.md)
work Assistant audits too, once their setup installs `wordpress` and allows `api_get` and `job_write` (and denies
`api_write`). A session's only site write is `job_write`, which CADE sends only for the approved items of the job it
holds. Nobody is there to choose, so an unattended session never approves a plan. On a domain opted in, the plan approves itself and the
session goes on to the fixes; elsewhere the plan waits for a person and the session ends. With no shell, the outside
view is always the thinner one.

## What the skill never does

- Starts an audit without your yes.
- Starts a crawl, reads or fixes Site health findings, or humanizes text, inside the job.
- Writes anything before the plan is approved, for an item you did not choose, or with a value other than the plan's.
- Approves a plan in the chat without your choice, or in an unattended run.
- Deactivates a plugin, or edits robots.txt, a firewall or a server file: those go to a person.
- Changes an article CADE published (those change through the article's publication), or points a canonical off the
  domain.
- Runs the indexing script in a loop or for more than 10 pages, or calls a blocked fake-Googlebot request a blocker.
- Clears the whole site for a one-page change.

## When something is refused

| You see | Means | Next step |
|---|---|---|
| `no_wordpress_connection` | The domain has no WordPress connection | Connect the site first |
| `start_limit` | Three audits were started on the domain today (UTC) | Work the open one, or start tomorrow |
| `url_off_domain` | A page you named is not on the domain | Name pages of the domain only |
| `409 JOB_NOT_CLAIMED` | Claude does not hold the job at its fixes: the lease ran out, someone else took it, or the plan is not approved yet | Claude claims it again once; nothing was sent |
| `409 ITEM_NOT_APPROVED` | A write for an item that was not chosen | Nothing was sent. Approve a new audit's plan with that item |
| `409 PLUGIN_ROUTE_MISSING` | The site's plugin predates that route | Update the plugin, then start a new audit |
| `403 ACCESS_LEVEL_TOO_LOW` | The connection's level does not open that route | The inside indexing check needs `full`; Claude goes on with the outside view and Search Console |
| `no_seo_plugin`, `several_seo_plugins`, `seo_plugin_not_set_up` | No SEO plugin, more than one, or Rank Math's setup wizard not finished | A person installs one, removes the extra, or finishes the wizard |
| `stale_version` | Someone changed the page or settings since Claude read them | The item is marked failed and not sent again; a new audit plans it from what the site holds now |
| `clear_all_too_soon` | The whole site was cleared less than 10 minutes ago | Claude clears the changed pages one by one |

## Customers

Customers' and resellers' assistants work the same job through the customer marketplace's own `seo-audit` skill once
it ships. They cannot start an audit from a chat: the person presses **Start audit** on the Assistant audit tab, and
the outside view is always the thinner one. A plan their assistant worked always waits for a person.

All domain names in this page are made-up examples.
