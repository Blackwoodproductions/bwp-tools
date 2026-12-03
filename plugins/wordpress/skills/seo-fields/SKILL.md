---
name: seo-fields
description: Read and change a CADE domain's per-page SEO fields - SEO title, meta description, canonical, noindex, social (Open Graph) text and focus keyword - in one shape whichever of Yoast SEO, Rank Math or All in One SEO the WordPress site runs, saved through that SEO plugin's own code; show what the plugin stores and what visitors actually see, read every write back, and undo it exactly. Reads for every operator; writes for cade-mcp admins, after the person's yes. Use for "change the meta description of the about page on {domain}", "what SEO title does {domain}'s home page show", "noindex the thank-you page", "set the canonical of this post", "the title Google shows is wrong", "undo the SEO change on {domain}".
---

# SEO fields of a page

Load the `manage` skill first. It finds the site's connection (`{wp}` below), and its write steps apply here: show the change, wait for a clear yes, send once, check.

The site's plugin answers `seo-toolkit/seo-fields` for the one SEO plugin the site runs. Every field in one shape:

| Field | Holds | Empty (`""`) means |
|---|---|---|
| `title` | the SEO title, up to 200 characters | the SEO plugin's title template builds it |
| `description` | the meta description, up to 500 characters | the SEO plugin's default, often none |
| `canonical` | an `http` or `https` address | the page's own address |
| `robots_index` | `index`, `noindex` or `default` | `default`: the SEO plugin's setting for that post type |
| `social_title`, `social_description` | Open Graph text; Twitter cards show it too | follow `title` and `description` |
| `focus_keyword` | the SEO plugin's focus keyword. Rank Math keeps a comma list, the first being the focus | none |

## Steps

1. **Find the page id.** The homepage: `api_get("{wp}/settings")`, `page_on_front` when `show_on_front` is `page`. Any other address: its last path segment as `slug` in `api_get("{wp}/pages", {"slug": "...", "_fields": "id,link"})`, then `posts`; keep the item whose `link` is the address.
2. **Read:** `api_get("{wp}/seo-toolkit/seo-fields/{id}")` answers `plugin`, `version`, `stored` (what the SEO plugin holds) and `effective` (what it prints after its templates). Report from `effective`: that is what visitors and search engines get. An empty stored title next to a long effective one means the template builds it.
3. **Work out the change.** Only the fields that need it. A good title is about 50 to 60 characters and a description 140 to 160; both plain text, no markup. On an article CADE published, the site plugin also sets a title from the article's keyword, and the SEO plugin's title usually wins: say which one `effective` shows.
4. **Show it and wait for a yes:** a table of field, now (`effective`, and `stored` when it differs), new. For `noindex`, say plainly that the page leaves search results; never noindex a page the person did not name.
5. **Send it once,** with the `version` you read:

   ```
   api_write("POST", "{wp}/seo-toolkit/seo-fields/{id}", confirm_path="{wp}/seo-toolkit/seo-fields/{id}",
             body={"confirm_route": "seo-toolkit/seo-fields/{id}",
                   "body": {"version": "{version}", "fields": {"title": "...", "description": "..."}}})
   ```

   The answer holds `stored`, the new `version`, `previous` (the old value of each changed field) and `cache` (that page's cache was cleared). Keep `previous` and the new `version`: they are the undo.
6. **Read it back:** `api_get` the same route again. Compare `effective` with what you sent. A field that still shows the old or the template's value was not taken: say so and stop. Then fetch the page as a visitor gets it, adding `?v=` and a new number; old without `?v=` but new with it means a cache the route did not reach: use the `clear-cache` skill.

## Undo

Send `previous` back as `fields` with the latest `version`, after the person's yes. After several writes to one page, merge their `previous` so the earliest value of each field wins, and send it once.

## Read-back traps

- **Canonical on a noindexed page.** Yoast SEO and Rank Math print no canonical while a page is noindexed; All in One SEO prints it. A missing canonical there is not a failed write.
- **All in One SEO** stores a title equal to its template as empty; `effective` still shows the text.
- **Staging copies.** Yoast SEO refreshes what it prints only on a site whose WordPress environment type is `production`: elsewhere a write is stored and `effective` keeps the old values.

## When the site refuses

The plugin's refusals come back in `data`, with `body` `{"error": ..., "code": ...}`:

| `code` | Means, and next step |
|---|---|
| `no_seo_plugin` | None of the three is active. WordPress then prints the post title and no description: installing an SEO plugin is the person's call |
| `several_seo_plugins` | More than one is active, and both print tags. Name them; a person deactivates all but one |
| `seo_plugin_not_set_up` | Rank Math prints nothing until its setup wizard is finished or skipped in wp-admin |
| `stale_version` | Someone changed the fields since you read them. Read again, show the new state, and ask again |
| `invalid_fields` | The message names the field: markup, too long, an unknown name, or a canonical that is not `http`/`https` |
| `not_found` | No post has that id: look it up again |
| `not_saved` | All in One SEO refused the save; pass its reason on |

CADE's own `PLUGIN_ROUTE_MISSING` means the site's plugin predates the route: update it as `manage` says. If it cannot be updated now and the site runs Yoast SEO, the fields can go through the page's `meta` instead (`fix-site-health`, `references/check-fixes.md`); say that this path does not work for Rank Math or All in One SEO.

## Never

- Write without the person's yes to the exact values.
- Retry a refused write, or send `stale_version` again with an old version.
- Change site-wide SEO settings or templates here: this skill changes one page at a time.
