# bwp-tools

Blackwood Productions' Claude plugins. This public repo **is** the marketplace (`.claude-plugin/marketplace.json`). It holds no secrets: prod data sits behind a company Google sign-in.

| Plugin | Gives you | Install it if you work on |
|---|---|---|
| `cade` | `cade-db-queries`, `cade-api`, `seo-api`, `cade-flower`, `cade-terms`, `check-for-seomoney-content`, `dump-clustered-content`, `cleanup-html-blocks`, `reconcile-wp-content`, `related-domains` (the CADE domains in a related line of business; via cade-mcp), `content` (generate BRON or CADE articles, republish one CADE article, retry a failed one; via cade-mcp), `jobs` (crawl, categorization, CSS analysis, keyword discovery, WordPress term sync, summaries, retry or cancel a scheduled task; via cade-mcp) + agent `cade-task-failure-auditor` | cade-service |
| `seolocal` | `seolocal-db-queries`, `seolocal-admin` (create domain, add keywords, change package — SEO Local staff admins; via cade-mcp), `subscriptions` (read and change a site's platform subscription), `migrate-domain` (move a legacy domain to CADE V2 and its Custom package; both for cade-mcp admins who are platform staff, via cade-mcp), `migrate-content` (the moved domain's next content step and the redirect list from its old addresses, whose redirects admins apply and undo; via cade-mcp) | seolocal-app |
| `ranking` | `ranking-db-queries` | ranking-service |
| `hosted` | `overview`, `site`, `check`: onboard sites onto CADE's hosted renderer (create the connection with its pages address, the rewrite or DNS change per host for both addresses, the rewrite check that names who answered, which rule to copy again and the fix; via cade-mcp, creating a connection is for admins) | hosted renderer onboarding |
| `manual` | `work-jobs`, `article`, `site-profile` (service prices included), `keywords`, `topical-map`, `funnel-plan`, `funnel-pages`, `map-review`, `faq`, `summary`, `feedtext`: work CADE manual-mode jobs with your own Claude (start and claim jobs, Assistant audits and GMB audits included, whose stages `wordpress:seo-audit` and `wordpress:fix-gmb-audit` write, write each job type's stages from its packet (find keywords, topical maps and their revisions, funnel plans, funnel pages, page changes, recommendations and map reviews included), fix CADE's findings, research keywords, run jobs unattended in a `claude -p` loop, see [unattended runs](plugins/manual/skills/work-jobs/unattended.md); via cade-mcp) | manual-mode jobs |
| `wordpress` | `setup`: set up a domain's WordPress publishing from the site address, a WordPress login and an application password sent by one-time link, never through the chat (connection, health check, SEO plugin, organization, homepage schema, authors with profile pages and Person schema, readiness), and change or remove any of it; `manage`: read and change a domain's WordPress site through its stored CADE connection, any core `wp/v2` route the site's access level opens (posts, pages, menus, media (with uploads), comments, widgets, settings, and users, plugins and themes), plus site-wide CSS on any theme, Elementor pages and templates and the FAQ and blog addresses through the site's plugin; `fix-site-health`: fix the domain's SEO audit findings one at a time, each recorded with its finding until a new audit confirms it; `fix-gmb-audit`: work a GMB audit job, a Google Business Profile audit whose site fixes are written after a person approves them and whose profile fixes stay a to-do list for people; `clear-cache`: clear the site's page caches through its own cache plugins, one page or the whole site, and name a cache it cannot reach; `seo-fields`: read and change a page's SEO title, description, canonical, noindex and social text, and the site's SEO settings (title templates, noindex of archives and post types, sitemap, separator, organization), whichever of Yoast SEO, Rank Math or All in One SEO the site runs, and undo it; `indexing-blockers`: find what keeps the site or a page out of Google and whose code does it, from a paced local script, the site plugin's diagnostics and Search Console; `humanize`: reword a page or post so it reads as written by a person, every rewrite checked against the business's rules, flagged ones repaired once or put back, and nothing written before a yes to the whole table (admins only); `nofollow-links`: make the off-site links of one article or a list of articles nofollow, the site's own links left followed, one table and one yes for the list; `seo-audit`: work an Assistant audit job (what keeps up to 10 pages out of Google and what the SEO plugin holds, one plan a person approves in the chat or the dashboard, then only the approved changes, each read back), never Site health or humanizing; `fix-page-speed`: report the site's PageSpeed results (scores, slowest pages, findings counted across the site) and plan what can be changed from WordPress and what needs a person (the report also needs `bwp-core` installed and DBHub signed in), and inside an attended PageSpeed fixes job have the site's plugin serve WebP copies of the images Google flagged, on any theme or page builder (site-wide at the same size, or narrower on one page), each batch of writes shown first, and roll them back or switch them off outside a job after a typed yes; via cade-mcp, reads for every operator, writes for admins, an Assistant audit's, Site health fixes job's or PageSpeed fixes job's approved changes for whoever holds the job | editing a customer's WordPress site |
| `bwp-rw` | `execute_sql_{cade,seo,ranking}_rw`: **UPDATE** access to prod (SELECT + UPDATE only, never DELETE); `bwp_admins` only | only if you need to fix row state |
| `bwp-core` | The shared connectors: **DBHub** (read-only SQL over prod) and **Logfire** | installed automatically with the three above |

Skills are namespaced by plugin: `/cade:cade-api`, `/seolocal:seolocal-db-queries`, …

Step-by-step walkthroughs with worked examples (package changes with a keyword set, replacing keywords, Agentic sets, troubleshooting, onboarding a site on the hosted renderer): [`docs/`](docs/README.md).

## 1. Install (Claude Code)

```bash
claude plugin marketplace add Blackwoodproductions/bwp-tools

# from inside each repo you work on
cd cade-service     && claude plugin install cade@bwp-tools     --scope local
cd seolocal-app     && claude plugin install seolocal@bwp-tools --scope local
cd ranking-service  && claude plugin install ranking@bwp-tools  --scope local
```

`--scope local` enables the plugin for that repo only (written to its gitignored `.claude/settings.local.json`). Start Claude in the repo, or run `/reload-plugins` in an open session.

Then sign in once: `/mcp` → `plugin:bwp-core:dbhub` → **Authenticate** with your **@blackwoodproductions.com** Google account (other accounts are refused), and do the same for Logfire. That's it for the `*-db-queries` skills and Logfire.

## 2. Extra setup for the cade script skills

`cade-api`, `seo-api`, `cade-flower`, `cade-terms`, `check-for-seomoney-content`, `dump-clustered-content`, `cleanup-html-blocks` and `reconcile-wp-content` run Python scripts. For those:

- Run Claude from the **cade-service repo root**, with its `venv/` set up (the scripts use `venv/bin/python`) and a valid `.env`.
- Create `.claude/skills.settings.prod.json` in cade-service (gitignored). Add `…stg.json` / `…local.json` only if you target those envs.

| Block | Keys | Used by |
|---|---|---|
| `cade-api` | `api-key` · `api-url` *(optional, bare host)* · `wp-plugin-api-key` *(optional)* | cade-api |
| `seo-api` | `api-key` *(seo-service `SEO_SERVICE_API_KEY`)* · `api-url` *(optional, bare host)* | seo-api (prod + local only; there is no seo-service staging) |
| `cade-flower` | `url` · `user` · `password` | cade-flower |
| `cade-db-queries` | `host` · `port` · `user` · `pass` · `db-default` | dump-clustered-content, check-for-seomoney-content, reconcile-wp-content |
| `cade-terms-merge` | `database_url` *(write-capable role)* · `credential_encryption_key` · `crawler_proxy_urls` *(optional)* | cade-terms (reconcile-wp-content reads its encryption key too) |

```json
{
  "cade-api":         { "api-key": "…" },
  "seo-api":          { "api-key": "…" },
  "cade-flower":      { "url": "…", "user": "…", "password": "…" },
  "cade-db-queries":  { "host": "…", "port": 5432, "user": "…", "pass": "…", "db-default": "seo-acg" },
  "cade-terms-merge": { "database_url": "postgresql://…", "credential_encryption_key": "…" }
}
```

Fill in only the blocks for the skills you use. Ask Fernando for the values.

- **Environment:** scripts default to prod. Use `--env stg|local` per call, or `export CADE_SKILL_ENV=stg` for a session. A missing settings file fails loudly and never falls back to prod.
- **Direct-DB scripts** (dump, seomoney check, reconcile, cade-terms) connect straight to prod Postgres, so your IP must be allowlisted. `reconcile-wp-content` also needs `psql`.

## 3. UPDATE access (`bwp-rw`, optional)

Only people on the `bwp_admins` list get in (ask Fernando to be added). Then:

```bash
claude plugin install bwp-rw@bwp-tools   # user scope: available in every repo
```

`/mcp` → `plugin:bwp-rw:dbhub-rw` → **Authenticate** and sign in with your **@blackwoodproductions.com** Google account. An account not on the list gets 403.

## 4. Claude Desktop / Cowork

Customize → Plugins → **Add marketplace** → `Blackwoodproductions/bwp-tools` → install `cade`, `seolocal` or `ranking`. You need a paid plan, not a GitHub account. When the DBHub connector asks, sign in with your **@blackwoodproductions.com** Google account.

| | Claude Code / Desktop *Code* tab | Desktop chat / Cowork |
|---|---|---|
| `*-db-queries` skills (read) + Logfire | ✅ | ✅ |
| `cade:related-domains` (sign in to cade-mcp when asked) | ✅ | ✅ |
| `cade:content`, `cade:jobs` (sign in to cade-mcp when asked) | ✅ | ✅ |
| `manual` skills (sign in to cade-mcp when asked; batches run one sub-agent per job, unattended loops run, and a job that waits for a person is watched in the background, in Claude Code only) | ✅ | ✅ |
| `wordpress:setup`, `wordpress:manage`, `wordpress:fix-site-health`, `wordpress:clear-cache`, `wordpress:seo-fields`, `wordpress:indexing-blockers`, `wordpress:humanize`, `wordpress:nofollow-links`, `wordpress:seo-audit`, `wordpress:fix-gmb-audit` (sign in to cade-mcp when asked) | ✅ | ✅ |
| `wordpress:fix-page-speed` (install `bwp-core` too for the report; sign in to DBHub and cade-mcp when asked. Its PageSpeed fixes job needs cade-mcp only and an attended session) | ✅ | not tried yet |
| `cade-task-failure-auditor` agent | ✅ | Cowork only |
| `bwp-rw` (UPDATE, `bwp_admins` only) | ✅ | ✅ |
| cade script skills (§2) | ✅ | ✗ |

## 4b. wp-migration (Claude Desktop)

Drives Premium SEO → CADE site migrations through the `cade-mcp` connector: overview, per-site runbook, verification, link sync, the 14-day watch, and hiding CADE/BRON articles from a site's blog page.

1. Customize → Plugins → **Add marketplace** → `Blackwoodproductions/bwp-tools`.
2. Install `bwp-core` and `wp-migration`.
3. When `cade-mcp` asks, sign in with your **@blackwoodproductions.com** Google account.
4. Try: "migration overview", "migrate example.com", "verify example.com", "watch check", "hide the BRON articles from example.com's blog".

Every write asks for confirmation and repeats the domain. A site another operator owns needs their OK (`force`).

## 4c. Claude Team (org install)

A plugin or connector you add from your own Customize page is **individual**: only you get it. To give the whole Team org access, an **Owner** sets it up once in the org admin settings.

**Owner, once:**

1. Org admin settings → plugins: add the marketplace `Blackwoodproductions/bwp-tools`, then enable `bwp-core`, `cade`, `seolocal`, `ranking`, `wp-migration`, `manual` and `wordpress` for the org. `bwp-rw` is safe to enable too: anyone not on `bwp_admins` gets 403.
2. Org admin settings → connectors: if members need these outside the plugins, add them as custom connectors:
   - `https://dbhub.imagehosting.space/mcp` (DBHub)
   - `https://logfire-us.pydantic.dev/mcp` (Logfire)
   - `https://cade-mcp.imagehosting.space/mcp` (cade-mcp)
3. For Claude Code, go to Organization settings → Claude Code → Managed settings and add:
   ```json
   {
     "extraKnownMarketplaces": { "bwp-tools": { "source": { "source": "github", "repo": "Blackwoodproductions/bwp-tools" } } },
     "enabledPlugins": { "bwp-core@bwp-tools": true, "cade@bwp-tools": true, "seolocal@bwp-tools": true, "ranking@bwp-tools": true, "wp-migration@bwp-tools": true, "manual@bwp-tools": true, "wordpress@bwp-tools": true }
   }
   ```
4. Remove your personal installs of the same plugins and connectors so you don't end up with two copies.

**Every member:** go to Customize → Connectors and click **Connect** on DBHub, Logfire and cade-mcp. Sign in with your **@blackwoodproductions.com** Google account; any other account is refused. A connector stays greyed out until you've connected it yourself, because nobody can sign in for you.

## 5. Updating

```
/plugin marketplace update bwp-tools
/reload-plugins
```

Desktop: click **Update** on the marketplace.

---

## Maintainers

**How DB access works**

```
you ── HTTPS ──▶ dbhub.imagehosting.space   (caddy-edge, seo-money-deployments)
   bwp-core   /mcp     ─▶ pomerium (Google sign-in) ─▶ dbhub   readonly tools, DB user claude_readonly (SELECT)
you ── HTTPS ──▶ dbhub-rw.imagehosting.space
   bwp-rw     /mcp     ─▶ pomerium (Google sign-in, bwp_admins only) ─▶ dbhub-rw   execute_sql_*_rw, DB user claude_rw (SELECT, UPDATE)
```

- Read tools: `execute_sql_*`, `search_objects_*`, `explain_sql_*` (readonly, 30 s timeout). Update tools: `execute_sql_*_rw`. The `claude_rw` role cannot INSERT, DELETE, TRUNCATE or run DDL.
- **Read access:** OAuth through Pomerium in front of DBHub. Only `@blackwoodproductions.com` Google accounts get in, so suspending someone in Workspace revokes them. Neither DBHub container has a token or a published port; Pomerium is the only way in. **Update access:** the same Google sign-in, limited to the emails in `bwp_admins` (`seo-money-deployments/ansible/group_vars/dbhub/all.yml`).
- Server side (DNS, DB users, secrets, deploy): `seo-money-deployments/docs/setup-dbhub-tutorial.md`.

**Change and release**

```bash
claude --plugin-dir plugins/bwp-core --plugin-dir plugins/cade   # live dev; /reload-plugins in-session
claude plugin validate plugins/cade                              # each plugin, and `.`
```

- Release: bump `version` in the plugin's `plugin.json`, merge to `main`. Users then update (§5).
- Never commit a secret: this repo is public.
- Grant or revoke update access: edit `bwp_admins` in the deployments repo, merge, run **Deploy DBHub**.
- Push access without a GitHub seat: add the person's SSH key as a **read-write deploy key** (Settings → Deploy keys) and delete it to revoke. `main` is protected, so changes land through PRs.
