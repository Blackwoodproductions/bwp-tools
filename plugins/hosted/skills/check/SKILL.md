---
name: check
description: Check a hosted site's rewrite rules or DNS and explain each failure: who answered (the renderer, Vercel, Netlify, Railway, Cloudflare, nginx, Apache), whether the route reached the renderer, the tenant resolved and the origin secret arrived, and the exact fix for that host. Use for "check the rewrite rules for {domain}", "is {domain} live on hosted", "why is {domain} unhealthy", "verify hosted {domain}", "check it again".
---

# hosted: check

A probe: CADE fetches the public base's status page with a fresh nonce, the pages address's status page when the site has one, and checks the renderer. It changes nothing on the client's site. Any operator may run it, and it needs no confirmation.

1. Call `hosted_check(domain)`. It always runs fresh. The answer comes back as `status` plus up to three checks:
   - `edge`: the public base reaches the renderer's articles destination;
   - `pages_edge`: the pages address reaches the renderer's pages destination; `null` when the site has no pages address. With one, the site is healthy only when both edges pass;
   - `renderer`: the renderer serves this tenant.

   Each check carries `passed`, `code`, `answered_by` and `message`. "has no hosted connection" means the site isn't onboarded: hand off to `hosted:site`.
2. Report one line: `PASS edge · PASS pages_edge · PASS renderer` (leave `pages_edge` out with no pages address), or the failing check with its code and who answered (`FAIL edge: not_deployed · vercel`).
3. For each failing check, from `references/checks.md`, in this order:
   - who answered;
   - what it means: did the route reach the renderer, did the tenant resolve, did the origin secret arrive (for a subdomain, DNS and TLS);
   - the fix for that host, quoting the matching block from `hosted:site` → `references/edge-recipes.md` when the fix is a config change.

   Use CADE's `message` as the evidence: it names the host, path or status it saw.
4. **`swapped_rule`** on either edge means the two rules point at each other's destination. Say which address failed (the message names it) and that its rule is the one to copy again: the articles rule's destination is `/t/{KEY}/`, the pages rule's `/t/{KEY}/.pages/`. Hand over that block from `hosted:site` → `references/edge-recipes.md`, never both.
5. **Pages that stopped answering.** For a site with a pages address, also read `api_get("/domains/{domain}/funnel-pages")`. A live page with `answering` `false` and `answering_problem` `setup_broken` means the address it sits under no longer reaches the renderer's pages destination: it answered once, and the rule changed since. Run the check above for which rule, and give its fix. `not_yet` means the rule is fine and the page has not been found yet: check again in a minute (reading the page, `api_get` on its id, probes it once more); do not send the client a fix.
6. A passing check with a `code` is a warning (`subdomain_proxied`): give its fix, but the site is live.
7. When the operator says it's fixed, run it again. `unreachable_dns` or `unreachable_tls` right after a DNS change is usually "correct, wait for the TTL" (up to an hour). Say that instead of asking them to undo the change.

`renderer_down` is ours, not the client's. Say so, and point at the hosted-renderer box (cade-service runbook). Don't send the client a fix.

## Never

- Call a site healthy from `hosted_sites` alone when the operator asked for a check: run `hosted_check`.
- Change the client's host or DNS yourself: hand over the fix.
- Guess a fix for a code that isn't in `references/checks.md`: give CADE's message and escalate to the hosted-renderer owner.
