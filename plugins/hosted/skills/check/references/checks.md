# Check codes

CADE probes `{public base}/.hr/status?nonce=…` with a signed token in the `x-request-token` request header.
- The status page answers only that signed probe. Opening it in a browser, or with `curl`, gets the site's own 404 page whether or not the rule works, so never ask a client to open it: run the check.
- Its status page echoes the nonce, the tenant it resolved and whether the origin secret arrived.
- When something else answers, CADE reads the response headers to tell who answered (`answered_by`):
  - `renderer`: the renderer's own "Not found";
  - `vercel`: `x-vercel-id`;
  - `netlify`: `x-nf-request-id`;
  - `railway`: `x-railway-request-id`, also when Cloudflare is in front of it (as for `vercel`);
  - `cloudflare`: `cf-ray`;
  - `nginx` or `apache`: the `server` header;
  - `other`: anything else, builders included.
- The renderer marks a response with `x-hr-tenant: {domain}` for CADE's signed probe only, never for a visitor; `answered_by` still names the host in front of it. On a page a CDN cached, CADE reads the site's own `{class_prefix}-main` element instead.
- In the subpath modes, once the status page passes, CADE also probes `{BASE}/.hr/status/`, `{BASE}` itself (it passes only when `x-hr-tenant` names the domain, and is skipped when the status page came back without that header) and `/.hr/status` at the site root, which only the renderer can answer. The first failure is reported in that order.

Recipes are in `hosted:site` → `references/edge-recipes.md`.

## Edge

| code | Means | Fix |
|---|---|---|
| `wrong_tenant` | The route reached the renderer, but with the wrong tenant: a typo in the domain inside the rewrite destination (`/t/{domain}/`), or `$host` giving `www.`. Also seen in the first minute after the connection is created, before the renderer picks it up, and when the answer's `x-hr-tenant` header names another domain. | Correct the destination to `/t/{domain}/` exactly, as in the host's recipe, and redeploy. If the connection is under a minute old, check again first. |
| `not_deployed` | The host answered 404 itself: the rewrite isn't deployed yet, or its `source`/`from`/`location` path differs from the public base. | Vercel and Netlify: confirm the deploy that has the rule is live (a preview deploy doesn't count). A Vercel dashboard rule whose destination ends in `:path*` instead of `$1` landed here before the renderer marked its answers; it is now `splat_missing`. nginx and Apache: reload, and compare the `location` or `ProxyPass` path with the public base. Node / Express (Railway): the route isn't mounted, its `app.use` path differs from the public base, or the service wasn't redeployed after adding it. |
| `catch_all_first` | The host answered 200 with its own page: the rewrite is missing, or an SPA catch-all (`/* → /index.html`) runs before it. | Put our rule above the catch-all and redeploy. Netlify: `_redirects` is read before `netlify.toml`, so a `/*` line there beats any toml rule; put our line first in `_redirects`. Also, the top deploy under Deploys must say **Published**: with auto publishing locked, a successful deploy is not live (*Publish deploy*). Vercel, by where the client set it up: a dashboard routing rule must be **Published** and switched on (a Draft does nothing); `vercel.json` rewrites must come first and reach a Production deploy, and if the file has `routes`, Vercel ignores `rewrites`, so use the routes form; a `routes` entry must sit above `{ "handle": "filesystem" }`. Node / Express (Railway): `express.static` or the SPA fallback is mounted above the route; move `app.use("{BASE}", …)` above them and redeploy. |
| `slash_unrouted` | The bare status page reaches the renderer, but `{BASE}/.hr/status/` (trailing slash) gets the client's own page, and so do `{BASE}/` itself, Premium SEO's old `{slug}-{id}/` article links and the BRON crawler's probe. New articles (`{BASE}/{slug}`) still work. Almost always Vercel's old `{BASE}/:path*` rewrite behind a catch-all. Also returned, with no `answered_by`, when that probe can't be fetched. | Vercel `vercel.json`: change the rewrite to `{BASE}/:path(.*)` → `…/t/{TENANT}/:path` and deploy to Production, or switch to the dashboard routing rule. Other hosts: make the rule cover every path under `{BASE}`. |
| `base_shadowed` | The status page reaches the renderer, but `{BASE}` itself doesn't: with a 2xx, a page the client's site already has there wins (a real `blog/index.html`, say), or the rule doesn't cover the bare base; with an error status, the rule covers only what is under `{BASE}` (a hand-written `location /blog/`). Visitors to `{BASE}` see the old page or an error. Also returned, with no `answered_by`, when `{BASE}` can't be fetched. Runs only when the status page carries `x-hr-tenant`. | Netlify: `200!` at the end of the `_redirects` line, or `force = true` in `netlify.toml`, then deploy and Publish. Vercel: a `vercel.json` rewrite runs after the site's files, so use the dashboard routing rule or a `routes` entry above `{ "handle": "filesystem" }`. Any host: or remove the old page. An error status: make the rule cover `{BASE}` itself too. |
| `splat_missing` | The rule reaches the renderer (its `x-hr-tenant` names the domain) but drops or mangles the rest of the address, so every address under `{BASE}`, the status page included, gets the renderer's article list (a 2xx) or its 404 (a 4xx, e.g. Vercel's literal `:path*`). Used to show as `catch_all_first` or `not_deployed`. | Netlify: the destination must end in `/:splat`. Vercel: a Regex rule or `routes` entry ends in `$1`; a `vercel.json` rewrite ends in `/:path` with source `{BASE}/:path(.*)`. |
| `http_status` | The host (or the renderer) answered another error status. | 5xx from the client's host: the rule is there but the proxy fails; check its upstream is `https://sites.imagehosting.space` with SNI on (nginx `proxy_ssl_server_name on`, Apache `SSLProxyEngine on`). 5xx with `answered_by: renderer`: ours; escalate. |
| `cf_no_route` | Cloudflare answered from the client's site: the request went through Cloudflare, but no Worker route matched. | Add the route `{domain}{BASE}*` to the Worker (and the `www.` one if the site serves www). |
| `not_proxied` | In Cloudflare mode, the answer didn't come through Cloudflare: the record isn't proxied, or the DNS change hasn't reached everyone. | Turn the proxy (orange cloud) on for the root record (and `www`). Right after a nameserver change, wait and check again. |
| `wrong_target` | In subdomain mode, something other than the renderer answers the subdomain. | Point the subdomain at `sites.imagehosting.space` with a CNAME (DNS only), and remove any A/AAAA record on that name. |
| `cached_copy` | Our status page came back, but a cached copy (old nonce): a CDN or cache in front stores `{BASE}/.hr/*`. | Exclude `{BASE}/.hr/*` from that cache (a Cloudflare Cache Rule "bypass", or the host's cache settings). `answered_by` names the cache. |
| `origin_secret_missing` | The route works and the tenant resolves, but the required `x-cade-origin` header didn't arrive. Articles answer 403 until it does. | Either an admin sets the secret in the host's secret store (Worker secret `ORIGIN_SECRET`, or the nginx/Apache environment variable in the recipe), or the connection stops requiring it. Never through this chat. |
| `swapped_rule` | The address reaches the renderer, but the renderer says it is the other one's destination: the articles rule points at `/t/{KEY}/.pages/`, or the pages rule at `/t/{KEY}/`. The message names the address; that is the rule to copy again. An older renderer that names no destination never fails this. | Copy that address's rule again from `hosted:site` → `references/edge-recipes.md`: the articles rule's destination is `/t/{KEY}/`, the pages rule's is `/t/{KEY}/.pages/`. Redeploy and check again. |
| `route_too_broad` | The client's site root also reaches the renderer: the Worker route or rewrite covers the whole site, so their homepage now shows our pages. **Urgent for the client.** | Narrow the route to `{domain}{BASE}*` (Worker) or the rule to `{BASE}/*` (others). |
| `unreachable_dns` | The public base's host doesn't resolve. | Subdomain: add the CNAME. Right after adding it, wait for the TTL. |
| `unreachable_tls` | The TLS handshake failed: no valid certificate yet. | Subdomain: the record must be DNS only, and CAA (if any) must allow `letsencrypt.org`; the next check retries the certificate. Subpath: the client's own certificate is broken; their host must fix it. |
| `unreachable_connect` | Nothing accepted a connection on port 443. | The host is down, or DNS points at a dead address: check the A/CNAME records. |
| `unreachable_timeout` | No answer within 15 s. | Usually the client's host or its proxy hanging; check again, then look at their host's logs. |
| `not_public` | The public base isn't public https on the domain: plain http, or it resolves to a private address. | Fix the DNS record. CADE only accepts https bases, so plain http here means the host redirects to http. |
| `bad_redirect` | The public base redirects to another host, or more than 5 times. | Usually `{domain}` ↔ `www.{domain}`: recreate the connection on the host the site really serves (an admin deletes the old one), or stop the redirect for `{BASE}`. |

Warning on a passing edge check:

| code | Means | Fix |
|---|---|---|
| `subdomain_proxied` | The subdomain works, but through Cloudflare's proxy. The certificate's issue or renewal will fail. | Set the subdomain's record to DNS only (grey cloud). |
| `post_refused` | Subpath modes. The pages work, but the client's host refuses a POST under `{BASE}`: CADE sends one signed POST to the status page and gets a 401, 403 or 405 that the renderer didn't send. The preview page's Approve and Reject can't be sent, and neither can the layout saved with them. | Allow every method (not only GET and HEAD) on the rule that forwards `{BASE}`, or approve the captured site header (the shell) and set the layout from the dashboard instead (cade-service runbook §5). A healthy result is cached for 7 days: force a re-check to see the warning on an existing site. |

## Renderer

| code | Means | Fix |
|---|---|---|
| `renderer_down` | The renderer itself didn't serve the tenant's status page. | Ours, not the client's: tell the hosted-renderer owner. Nothing to send the client. |
