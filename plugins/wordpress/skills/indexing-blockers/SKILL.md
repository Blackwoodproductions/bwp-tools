---
name: indexing-blockers
description: Find what keeps a CADE domain's WordPress site or a page out of Google, and whose code does it - WordPress's "discourage search engines" setting, the SEO plugin's noindex choices, a theme or plugin adding noindex or an X-Robots-Tag header, robots.txt, a maintenance page, a security plugin or firewall - from three views - a paced local script for what visitors and crawlers get, the site plugin's indexing diagnostics for which code did it, and Search Console for what Google got. Reads only; any fix goes through another skill with its own yes. Use for "is something blocking {domain} from Google", "why is {page} not indexed", "is a plugin noindexing {domain}", "Googlebot is blocked on {domain}", "check {domain} for noindex", "the site disappeared from search".
---

# Finding indexing blockers

This skill reads and reports. It changes nothing on the site.

Three views, each blind where another sees:

| View | Sees | Blind to |
|---|---|---|
| Outside: `scripts/outside_view.py` | what a visitor and a crawler get: status, redirects, robots tags and headers, canonical, challenge pages, robots.txt, a sitemap sample | who put a tag there; what the real Googlebot gets |
| Inside: `seo-toolkit/indexing-diagnostics` | WordPress's own setting, the SEO plugin's choices, which plugin, theme or core code added each tag or header | anything in front of WordPress: the host's firewall, Cloudflare |
| Google: Search Console | what Google fetched and indexed | why |

## Steps

1. **Outside.** With a shell, run the script for the home page and the pages in question (up to 10):

   ```
   python3 <skill-dir>/scripts/outside_view.py {domain} / /services/ /blog/some-post/
   ```

   It sends one request at a time, 2 seconds apart, at most 25 (redirect hops and the crawler fetches count), because some of our sites share a server that refuses
   everything after a burst. Run it once per question, not in a loop. Without a shell, fetch each page as a visitor
   with whatever web tool you have, and say that the outside view is thinner.
2. **Inside.** Load the `manage` skill to find `{wp}`. The route needs the `full` access level (`api_get("{wp}")`
   lists `plugins_and_themes`). Then, once per page:

   ```
   api_get("{wp}/seo-toolkit/indexing-diagnostics", {"url": "/services/"})
   ```

   With no `url` it checks the home page. Each answer also carries the site facts and robots.txt. The plugin fetches
   the page from its own server and records whose code did what (fields below).
3. **Sort each page** with the verdict test below. A page whose `browser` answer is `skipped` (the budget ran out) was not checked: give it no verdict, list it as not checked, and check it in a separate run. A robots.txt that answers a server error counts as disallowing everything. The `claims_to_be` fetches do not follow redirects: a 3xx there is not a block.
4. **Report** one line per page: the verdict, its confidence, the evidence, and where the evidence came from. Then
   say what to change and who changes it, and ask for the Search Console check where the verdict says so.

## Reading the inside answer

- `site.search_engines_discouraged: true` noindexes every page. It wins over everything else; under Rank Math or
  All in One SEO the SEO plugin prints that tag, but the setting is the cause.
- `site.maintenance_file: true`: WordPress is mid-update and answers 503 everywhere.
- `site.seo_plugin.noindex` lists the post types and archives the SEO plugin noindexes. `page.seo_plugin.stored`
  `noindex` is set on the page itself; `default` follows that list.
- In `trace`, each owner is `plugin:{folder}`, `theme:{folder}`, `mu-plugin:{file}`, `core` or `unknown`.
  - Who noindexes a page: the owner of the `wp_robots` change whose `added` holds `noindex`. WordPress core prints
    that tag, so `printed` shows `core`. Rank Math and All in One SEO print their own tag: read `printed`.
  - `headers`: each `X-Robots-Tag` WordPress sent and who sent it. `unknown` means it was sent while plugins
    loaded or outside the traced hooks.
  - `ended_in` not empty: the request ended inside that callback. A maintenance or coming-soon plugin, a redirect
    plugin or a security block; `page.status` says which.
- `trace: null` with a `status`: the request never reached WordPress. A page cache, a firewall or the host
  answered it. `error` instead of `status`: the site cannot reach itself (a host that blocks loopback requests, or a
  single PHP worker); go on with the outside view only.
- robots.txt with `X-Robots-Tag: noindex` from the SEO plugin (Yoast sends it) keeps robots.txt out of results,
  not the pages. Not a finding.
- `site.plugins_to_check`: security plugins may block or challenge crawlers; maintenance plugins replace pages.
  Name them when the outside view shows a block; their settings are checked in wp-admin, not here.

## The verdict test

For each page, the first row that holds:

| # | Evidence | Verdict |
|---|---|---|
| 1 | The browser fetch is blocked or challenged (`challenge`, or 401, 403, 429, 503) | Blocked for everyone. If `ended_in` or `plugins_to_check` names a plugin, that plugin; otherwise the host or edge firewall. A person must fix it |
| 2 | A noindex tag or header, and the inside view names its source | Blocked by that plugin, theme or setting. Name the setting to change |
| 3 | A noindex tag or header the inside view cannot see or names `unknown` | Blocked. The source is in front of WordPress (web server, host, CDN) or unknown |
| 4 | robots.txt disallows the page for Googlebot (`robots_txt_allows_googlebot: false`) | Blocked by robots.txt. Say whether it is a file (`robots_txt.file`) or generated, and which `robots_txt` change added the rule |
| 5 | The canonical points to another address | Not blocked. Google is told to index the other address |
| 6 | Only a `claims_to_be` fetch was blocked | Unproven. Ask for the Search Console check |
| 7 | None of these | No blocker found |

Each verdict carries a confidence:

| Confidence | When |
|---|---|
| Confirmed | Seen from outside and attributed from inside |
| Likely | Seen from one view only |
| Unproven | Rests on a `claims_to_be` fetch; needs Search Console |

## The trap

A request that claims to be Googlebot from this machine is a fake Googlebot. Firewalls block those on purpose, and the
real Googlebot, known by Google's addresses, still passes. On 2026-12-03 such a block was reported as a critical
finding on a client site and was wrong. So:

- Blocked for the browser too: a real block (row 1).
- Blocked only for a `claims_to_be` fetch: not a finding (row 6).

## Search Console

The script and the route show what is set up; only Google can say what Google got. Ask the person for one of:

- URL Inspection on the address, then "Test live URL": the page Google fetched, its status and whether indexing is
  allowed.
- Settings, Crawl stats: host status and the response codes of the last weeks.

## Fixes

Each fix is a separate, confirmed write through another skill:

| Cause | Fix, through |
|---|---|
| "Discourage search engines" | `manage`: a `settings` write of `{"blog_public": 1}`, when `api_get("{wp}/settings")` lists `blog_public` (the site's plugin adds it there); without it, the person unticks it in wp-admin, Settings, Reading. Then, when pages still show the old tag from outside, one whole-site clear with `clear-cache` |
| SEO plugin, one page | `seo-fields`: `robots_index` `index` or `default` |
| SEO plugin, a post type or archive | `seo-fields` settings half: `noindex.{type}` `false` |
| A plugin or theme | name the plugin and the setting; deactivating a plugin goes through `manage`, after the person's yes |
| Maintenance or coming-soon | the person turns it off in the plugin's settings |
| robots.txt file | the person edits or removes the file on the server |
| Host or edge firewall | the person allows the crawler at the host or CDN |

Then clear the page's cache with `clear-cache` and run the outside view again for that page.

**Inside a claimed Assistant audit job** (`seo-audit`), each fix is a plan item: the approved plan is the person's yes for a chosen one, and its write is a `job_write` naming the item, never an `api_write` or `audit_fix`.

## Refusals

| Answer | Means, and next step |
|---|---|
| `403 ACCESS_LEVEL_TOO_LOW` | The site's level is below `full`. Use the outside view and Search Console only, and say the inside view is missing |
| `data.status` 422 `url_not_on_site` | `url` must be a path or an address on this site |
| `409 PLUGIN_ROUTE_MISSING` | The site's plugin predates the route: update it as `manage` says |

## Never

- Deactivate a plugin to see whether indexing recovers. Name the plugin and the setting; a person decides.
- Edit robots.txt, a firewall or a server file.
- Call a blocked `claims_to_be` fetch a blocker.
- Run the script in a loop or for more than 10 pages at a time.
