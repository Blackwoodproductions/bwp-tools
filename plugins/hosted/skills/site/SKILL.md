---
name: site
description: Onboard one site onto CADE's hosted renderer. Read its facts, agree the public base, mode and pages address, create the hosted connection (admins), and hand over the exact rewrite or DNS change for the client's host (Vercel, Netlify, Cloudflare Worker, nginx, Apache, Node / Express on Railway, DNS). Use for "onboard {domain} on hosted", "set up the hosted renderer for {domain}", "connect {domain} to hosted", "edge setup for {domain} on Vercel".
---

# hosted: site

**Prod only. `hosted_connect(dry_run=false)` writes to prod CADE: the renderer serves the tenant within a minute, and the capture worker starts on the client's site.** Never act beyond what the operator asked; one write per confirmation.

## Before the write

- The operator **types the domain** to confirm. Pass exactly what they typed as `confirm_domain`; never fill it in yourself. A mismatch is refused with "nothing was sent".
- Only admins (`CADE_MCP_ADMINS`) may create a connection. Anyone else gets a refusal: relay it and stop.

## The runbook

| # | Step | How | Done when |
|---|---|---|---|
| 1 | Facts | `seo_domain_facts(domain)` and `api_get("/domains/{domain}/platform-connections")`. | bwp shows the domain, and CADE knows it (a 404 means it doesn't: stop). It has no connection yet. A WordPress or other connection: stop, because a domain has one platform and there is no switch. A hosted one already: it's onboarded; go to step 5 or `hosted:check` (its pages address is fixed: don't offer one). |
| 2 | Agree | `hosted_detect(domain)` first, and say what it found. Ask for the public base (`https://{domain}/articles` or `https://articles.{domain}`) and whether to require the origin secret (below). Ask where the site is hosted only when detection found no host. Pick the mode from `references/modes.md` (it maps the detection) and say why; the operator's word beats the detection. | The operator agrees base, mode, host and secret. |
| 3 | Pages address | Funnel pages sit under a **pages address**, a second word on the site's host (proposed `services`; the operator may pick another). In a sub-path mode that is `https://{domain}/services`. In subdomain mode it sits on the subdomain host, one word under the site's address (`{public_base}/services`, say `https://articles.{domain}/services`), because CADE refuses an address on another host. Say "pages address" and "the site's address" to the operator, never the variable name. Ask for it now: it is set only while the connection is made and never changed. **Never offer it** when the domain has a live article on any platform (`api_get("/domains/{domain}/publications")` shows one published) or a live page; say it stays with the pages under the articles address, and go to step 4. Otherwise run `hosted_pages_address(domain, segment, site_url=public_base)` (reads the live site; takes up to 45 s) and offer the word **only when `result` is `free`**. Any other result: say why in plain words (`crawled_pages`, `sitemap_pages`, `redirected`, `site_answers`: the site already uses that word, with the `examples`; `answers_everything`: the site answers every address, so offer no pages address at all; `reserved`, `same_as_articles`, `not_one_word`: pick another word) and ask for another word or to go on without. `site_answers` also appears when the site did not answer at all: retry once before refusing the word. `not_read_yet`: the site has not been crawled; offer `domain_job` crawl, then ask again, or go on without. | A free word is agreed, or the operator chose to go on without a pages address. |
| 4 | Create | `hosted_connect(domain, confirm_domain, mode, public_base, require_origin_secret, dry_run=true, pages_base)`: `pages_base` is the full address: `https://{domain}/{word}` in a sub-path mode, `{public_base}/{word}` in subdomain mode; left out when there is none. Show `would_create` and `existing`. Ask the operator to type the domain, then repeat the call with `dry_run=false` and their text as `confirm_domain`. CADE answering `409 PAGES_ADDRESS_FIXED` means something is live: nothing was stored; say so and create without a pages address. | The answer carries the new connection's `id`. |
| 5 | Edge setup | The host's block in `references/edge-recipes.md`, with `{TENANT}` = the domain and `{BASE}` = the public base's path (e.g. `/articles`). With a pages address in a sub-path mode, hand over the block a second time for the pages rule (`{BASE}` = `/{word}`, destination `/t/{KEY}/.pages/`), as the recipes explain. In subdomain mode there is no second block: the DNS record already covers the pages address. Hand it over whole, with the block's notes. | The operator has the snippets for the client's developer. |
| 6 | ⏸ **Human** | The client's developer deploys them. Stop here until the operator says it's live. | The operator says it's deployed. |
| 7 | Verify | Hand off to `hosted:check`. | `PASS edge · PASS pages_edge · PASS renderer` |
| 8 | Sitemap line | With a pages address, `hosted_sitemap_line(domain)`. `found`: nothing to do. `missing` or `no_robots`: give the operator `line` to hand to the client's developer to add to the site's robots.txt (a new file for `no_robots`). `unreadable`: say the site did not answer and read it again later. | The line is found, or handed over. |

The site serves the simple shell (a plain header and footer) until a captured one is approved. That step isn't in this plugin yet: cade-service's runbook §5 covers it.

A refusal starting `CADE <status>:` is CADE's own message, for example a public base that doesn't fit the mode, or a second hosted connection: explain it and fix the input. Anything else is the connector refusing: relay it as is.

## Sites that must not be linkable

Nothing on a hosted page names us or matches another client's page: class names, asset paths and the footer carry the site's own prefix, and our server's status page answers only CADE's signed check.

- **Recommend a sub-path mode** (`https://{domain}/articles`) for a site in a link network. The client's own host answers visitors, so nothing public points at our server.
- **Say what subdomain mode shows** before agreeing to it: the CNAME names our host, every subdomain site shares one IP, and each certificate is in the public logs. Code can't hide that.
- **The destination is `/t/{KEY}/`**, the connection's `path_key` from `hosted_sites`, never the domain.

## The origin secret

The renderer can require an `x-cade-origin` header carrying one secret shared by every tenant.

- **Default: don't require it** (`require_origin_secret=false`). The path key in the destination already keeps strangers off the renderer's own copies, and every article names the client's address as canonical.
- Require it only when an admin decides to and hands the value over themselves, outside Claude, into the host's secret store (a Worker secret, nginx or Apache environment).
- You never see, print or ask for the value, and it never goes into a committed file such as `vercel.json` or `netlify.toml`. Vercel and Netlify rewrites can't read a secret store, so those hosts run without it.
- Subdomain mode never uses it.

## Never

- Print, ask for, or accept the origin secret.
- Create a second hosted connection, or one on a domain with another platform's connection.
- Offer a pages address to a site with a live article or page, or one whose address check is not `free`; or change one that is set.
- Use `api_write` on `platform-connections` routes: `hosted_connect` is the gated path.
- Offer `front_door`: it isn't built.
- Change the client's host from this skill, even when a Vercel or Cloudflare tool is connected: hand over the snippet.
