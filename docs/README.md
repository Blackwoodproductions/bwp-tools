# Tutorials

Step-by-step walkthroughs for the staff-admin writes the `seolocal` plugin gives you through the `cade-mcp` connector. They work in Claude Desktop chat, Cowork and Claude Code alike: install `bwp-core` and `seolocal` (top-level README §1 or §4), sign in to `cade-mcp` with your `@blackwoodproductions.com` account, and you must be an SEO Local staff admin (`adminlevel 10`) or every write is refused.

| Tutorial | When you need it |
|---|---|
| [Change a domain's package with a new keyword set](package-change-with-keyword-set.md) | A customer moves package and hands you a CSV with their new keywords (the SEOM 5 → Agentic case). |
| [Replace or remove keywords on the current package](replace-keywords-on-the-same-package.md) | No package change, just a new set: drop some keywords, add others, keep the rest. |
| [Add Agentic keyword sets](add-agentic-keywords.md) | Add a main with its members to an Agentic domain without touching the existing ones. |
| [Troubleshooting package and keyword changes](package-change-troubleshooting.md) | A refusal you don't understand, a preview that isn't what you expected, or an old article that is still live. |

Every write is a dry run until you repeat it with `dry_run=false`, and every write repeats the domain in `confirm_domain`. The assistant does this for you; the tutorials show the calls so you can read what it did.

## Hosted renderer

The `hosted` plugin onboards a client site onto CADE's hosted renderer through the same `cade-mcp` connector: install `hosted` and sign in. Reads and the rewrite check are open to every operator; creating a connection is for admins.

| Tutorial | When you need it |
|---|---|
| [Onboard a site on the hosted renderer](hosted-onboarding.md) | A client's articles should appear under their own domain (`/articles` or `articles.`) without WordPress. |

## CADE content and jobs

The `cade` plugin's `content` and `jobs` skills queue articles and domain jobs through the same `cade-mcp` connector: install `bwp-core` and `cade` and sign in. Any operator may use them. Each write repeats the domain in `confirm_domain`, and a site another operator is migrating needs their OK (`force`).

| Skill | When you need it |
|---|---|
| `cade:content` | New BRON or CADE articles for a domain (for example "queue 3 BRON articles on example-plumbing.com"), one CADE article republished because it never reached the site, or a failed article retried. It reads the domain's connections and schedules first and picks the tool for its platform and strategy. |
| `cade:jobs` | A fresh crawl, categorization, CSS analysis, keyword discovery, WordPress term sync or keyword summary, or a scheduled task retried or cancelled. It checks what is already queued first. |

## WordPress sites

The `wordpress` plugin reads and changes a domain's WordPress site through its stored CADE connection: install
`wordpress` and sign in to `cade-mcp`. Reads are open to every operator; writes are for cade-mcp admins, each shown
first and sent after a yes.

| Page | When you need it |
|---|---|
| [Audit and fix a WordPress site](audit-and-fix-a-site.md) | An Assistant audit job (`seo-audit`): what keeps pages out of Google and what the SEO plugin holds, one plan a person approves, then only the approved changes, each read back. |
| [SEO plugins and indexing blockers](seo-plugins-and-indexing-blockers.md) | What the skills do with Yoast SEO, Rank Math and All in One SEO, and how they find the plugin, theme, setting or firewall that keeps a page out of Google. |

All domain names, ids and keywords in these pages are made-up examples. Look up the real ones with the SQL shown in each tutorial.
