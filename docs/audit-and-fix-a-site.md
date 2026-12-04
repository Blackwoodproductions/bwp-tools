# Audit and fix a WordPress site

The `wordpress` plugin's `seo-audit` skill runs a whole-site SEO check and fix in one request: it reads CADE's Site
health audit, finds what keeps pages out of Google, shows one plan, fixes the parts you pick through the other
`wordpress` skills, clears only the caches that need it, and reports every change with its undo. Nothing on the site
changes without your yes.

How the skill handles Yoast SEO, Rank Math and All in One SEO, and how it decides whether a plugin, theme, setting or
firewall blocks indexing, is in [SEO plugins and indexing blockers](seo-plugins-and-indexing-blockers.md).

## Before you start

**Install or update the plugin.** You need `wordpress` 0.10.0 or later.

Claude Code:

```bash
claude plugin marketplace add Blackwoodproductions/bwp-tools   # first time only
claude plugin install wordpress@bwp-tools                       # first time only
```

To update an existing install, run `/plugin marketplace update bwp-tools` and then `/reload-plugins`. In Claude
Desktop or Cowork: Customize → Plugins → the bwp-tools marketplace → **Update**, then install or enable `wordpress`.

**Sign in to cade-mcp** with your `@blackwoodproductions.com` Google account: `/mcp` → cade-mcp → **Authenticate** in
Claude Code, or Customize → Connectors → **Connect** in Desktop.

**Know what you may do.**

| You are | You can |
|---|---|
| Any signed-in operator | Run the audit read, the indexing check and get the plan. Nothing is written |
| A cade-mcp admin (your email in `CADE_MCP_ADMINS`) | Also start a crawl and audit, make the fixes and clear caches, each after a yes |

**Check the site.** The domain needs a WordPress connection in CADE. What the skill can do depends on the site's
SEO Toolkit plugin (cade-seo) and on the connection's access level:

| Needs | For |
|---|---|
| cade-seo 0.18.0 or later | Clearing page caches through the site's cache plugins |
| cade-seo 0.19.0 or later | SEO titles, descriptions, canonicals and noindex for Yoast SEO, Rank Math and All in One SEO; the SEO plugin's site-wide settings; the inside indexing check; unticking "Discourage search engines" |
| Access level `full` (the default) | The inside indexing check, which sits with plugins and themes. Every level opens SEO fields, SEO settings, WordPress settings and the cache |

On an older plugin those routes answer `409 PLUGIN_ROUTE_MISSING`. The skill then says so, works with what it has
(the outside indexing view, Search Console, Yoast SEO fields through page meta), and offers to update the plugin:
ask "update the plugin on example-plumbing.com" (an admin write).

## Run it

Ask in plain words, or call the skill by name:

```
audit and fix example-plumbing.com
run an SEO audit on example-plumbing.com
full SEO check of example-plumbing.com
/wordpress:seo-audit example-plumbing.com
```

For a Search Console audit, use the `seo-gsc-wizard` plugin instead; `seo-audit` works from CADE's own crawl.

## What happens

```mermaid
sequenceDiagram
    participant You
    participant Claude as Claude (seo-audit)
    participant CADE
    participant Site as WordPress site
    Claude->>CADE: latest Site health run
    Claude->>You: older than 7 days: start a new crawl and audit?
    You->>Claude: yes
    Claude->>CADE: crawl and audit, then the findings
    Claude->>Site: indexing check from outside and inside
    Claude->>You: one plan, indexing blockers first
    You->>Claude: which parts to fix
    Claude->>Site: each fix after its own yes
    Claude->>Site: cache clear, only where pages still show old content
    Claude->>You: every change with its undo, and a new audit offered
```

*One run of the skill. Every arrow into the site, and the crawl, waits for your yes.*

1. **The audit run.** Claude reads the latest Site health run. When it is missing or its crawl is more than 7 days
   old, Claude offers a new crawl and audit, starts it after your yes, and tells you each step until it finishes. If
   you say no, it plans from the old run and puts its date at the top.
2. **Indexing.** Claude checks the home page and the pages behind the audit's indexing findings (1.04, 1.06 to 1.08,
   1.13), at most 10 pages: from outside, the way a visitor and a crawler get them (a paced local script in Claude
   Code; in Desktop Claude fetches the pages itself and says the view is thinner), and from inside, through the site
   plugin's diagnostics, which name the plugin, theme or setting behind each noindex. Each page gets a verdict and a
   confidence (confirmed, likely, unproven).
3. **The plan.** One table, in this order: what keeps pages out of Google, the findings Claude can fix (most severe
   first), SEO field and setting changes not tied to one finding, and what needs a person. A page behind a blocker is
   marked **held**: its fixes wait, because a title does nothing on a page Google may not index. Advisory findings
   come last, "only if you ask". Claude asks which parts to fix; the default is the blockers first.
4. **Fixes.** Each group goes to its skill (`fix-site-health` for findings, `seo-fields` for SEO fields and
   settings, `manage` for WordPress settings), which shows its own table of current and new values and waits for its
   own yes. A yes never covers the next group. "Discourage search engines" is unticked through WordPress's settings
   when the site's plugin offers it; otherwise Claude tells you where to untick it and waits. Once a blocker is
   cleared, Claude checks one blocked page again and releases the held pages. If you ask to fix a held page anyway,
   Claude does it and tells you it will not show in Google until the blocker is gone.
5. **Cache.** Only pages that changed and still show old content from outside are cleared, one at a time. An SEO
   field write already clears its own page. A site-wide change (a settings write, or the noindex setting unticked)
   gets one whole-site clear.
6. **Report.** Every change, page by page, with the finding it fixes and its undo; what is still held; what needs a
   person, with the audit's fix text to pass on; and an offer of a new crawl and audit to confirm. Each fix shows as
   `waiting` until that audit runs, then `confirmed` or `still_failing`.

## A short example

> **You:** audit and fix example-plumbing.com
>
> **Claude:** The latest Site health audit uses a crawl from 24 November, 10 days ago. Shall I start a new crawl and
> audit first?
>
> **You:** yes
>
> **Claude:** *(after the run)* Score 31. Every page tells Google not to index it: WordPress's "Discourage search
> engines" is ticked (confirmed from outside and inside). Plan: 1. untick it, 2. shorten two SEO titles (held),
> 3. add one meta description (held). May I untick "Discourage search engines"?
>
> **You:** yes
>
> **Claude:** Unticked and read back. Pages still showed the old tag from the cache, so I need one whole-site cache
> clear. Clear it? *(then a table for the two titles, a yes, then one for the description, a yes)*
>
> **Claude:** Done. Four changes, each with its undo. The fixes show as waiting until the next audit; shall I start
> one?

## What the skill never does

- Starts humanizing, or rewrites page text for an advisory finding you did not name.
- Writes anything, starts a crawl or clears a cache without your yes, or lets one yes cover two groups.
- Deactivates a plugin to test whether indexing comes back, or edits robots.txt, a firewall or a server file.
- Runs the indexing script in a loop or for more than 10 pages, or calls a blocked fake-Googlebot request a blocker.
- Clears the whole site for a one-page change.
- Edits an article CADE published (its `meta` holds a `cadeID`); those change through the article's publication.

## When something is refused

| You see | Means | Next step |
|---|---|---|
| `404 NO_AUDIT_RUN` | The domain has never been audited | Let Claude start a crawl and audit (admins) |
| `409 PLUGIN_ROUTE_MISSING` | The site's plugin predates that route | Update the plugin, then ask again |
| `403 ACCESS_LEVEL_TOO_LOW` | The connection's level does not open that route | The inside indexing check needs `full`; Claude goes on with the outside view and Search Console |
| `no_seo_plugin`, `several_seo_plugins`, `seo_plugin_not_set_up` | No SEO plugin, more than one, or Rank Math's setup wizard not finished | A person installs one, removes the extra, or finishes the wizard |
| `stale_version` | Someone changed the page or settings since Claude read them | Claude reads again and asks again |
| `page_count_mismatch` | A post type would be hidden from search without its current page count | Claude shows the count and asks again |
| `clear_all_too_soon` | The whole site was cleared less than 10 minutes ago | Clear one page, or wait |

## Customers

Resellers and admin accounts in the customer marketplace (`seo-toolkit-hq/seo-toolkit`, plugin `wordpress` 0.11.1 or
later) get the same six steps when they ask "audit and fix {domain}" or "full SEO check": they live in that plugin's
`fix-site-health` skill, because the customer side already calls the audit Site health. The differences: Claude cannot
start an audit there, so it asks the person to press **Run audit** on the Site health report (up to 5 a day per site);
the outside view is Claude's own page fetch, with no script.

All domain names in this page are made-up examples.
