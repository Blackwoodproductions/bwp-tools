---
name: manage
description: Manage a CADE domain's WordPress site through its stored connection - read and change posts, pages, media (with image, PDF and video uploads), menus, categories, comments, widgets, templates and settings, site-wide CSS on any theme, Elementor pages and templates, and the addresses the FAQ pages and our articles sit under, and where the site's access level allows it, users, plugins and themes. Reads are open to every operator; writes are for cade-mcp admins and are shown to the person and sent only after their yes. Use for "edit the about page on {domain}", "add a link to the menu on {domain}", "add this CSS to every page of {domain}", "fix the blog template spacing", "change the heading on the Elementor home page", "edit the Elementor footer", "move the FAQs on {domain} to /faq/", "move the articles on {domain} under /blog/", "which plugins are active on {domain}", "restore the previous version of a post", "upload this image to {domain}".
---

# WordPress management

CADE forwards one WordPress REST call under the site's `wp/v2`, or to one of the few `seo-toolkit/` routes of the site's own plugin (cade-seo), with the connection's stored credential. You reach it through the cade-mcp tools `api_get` and `api_write`. A read changes nothing. A write changes the live site at once, for every visitor.

Every call uses this CADE path, called `{wp}` below:

```
/domains/{domain}/platform-connections/{connection_id}/wordpress
```

## Find the site and its connection

1. `api_get("/domains/{domain}/platform-connections")` lists the domain's connections. Use the `id` of the one whose `platform_type` is `wordpress`. A domain without one has no WordPress connection, so nothing here applies to it.
2. `api_get("{wp}")` gives the site's access level and the route groups it opens: content, configuration, users, plugins_and_themes. Check it before offering user, plugin or theme work.

## Read

`api_get("{wp}/{route}", params)`. The route is the WordPress route under wp/v2, such as `pages` or `posts/412`; query values go in `params`, such as `{"search": "about", "_fields": "id,title,link,status"}`.

- The answer's `data` holds WordPress's own `status` and `body`, and for a list `total` and `total_pages`.
- Use `_fields` and `per_page` to keep answers small. CADE cuts a long body and says `truncated: true`; the connector cuts anything over 100,000 characters and returns `{"truncated": true, "head": ...}`.
- Use `{"context": "edit"}` before a change, to see the raw text that will be edited.

The routes, fields and filters are in `references/content-and-configuration.md`. For users, plugins and themes, load `references/users-plugins-themes.md`.

## Change

Writes are for cade-mcp admins; anyone else is refused before anything is sent. Follow these steps for every write, one change at a time.

1. **Read first.** Fetch the item with `context=edit`, so the change starts from what the site holds now.
2. **Show the change.** Name the site, the method, the route, and each field with its current and new value. For long text, show the changed passage, not the whole page. For a change to page content, check the pages lock first (The site's own pages, below) and put its warning above the change.
3. **Wait for a clear yes.** A yes to an earlier change does not cover this one. Asking for a change is not a yes to the exact values you chose.
4. **Send it:**

   ```
   api_write(method, "{wp}/{route}", confirm_path="{wp}/{route}",
             body={"confirm_route": "{route}", "body": {the fields that change}})
   ```

   `method` is POST (create, or update), PUT (update) or DELETE; PATCH is not a route here. `confirm_path` repeats the path and `confirm_route` repeats the WordPress route, both exactly. A DELETE also takes `destructive=true`, and its body is only `{"confirm_route": "{route}"}`. A write is sent once and never retried, and is audited with your email.
5. **Read it back** and tell the person what the site now shows, with the page address.

If no answer comes back from a write, the change may or may not have been made: read the item before trying again.

**Inside a claimed Assistant audit job** (`seo-audit`, at its `fixes` stage), the approved plan is the person's yes for a chosen item, so step 3 is skipped: write only that item's `proposed` value, and send step 4 as `job_write(job_id, method, route, confirm_route, item_id, body)` with the same method and route, the item's id and the inner `body` (a DELETE takes no `destructive` and sends no body), never `api_write`. Any operator who holds the claim may send it, admin or not.

## The site's own pages

A domain can be set to leave the site's own pages, the ones we did not write, unchanged, because the customer's agreement forbids changes to them. The setting does not block a write from this skill, so you warn the person before they decide.

It covers a page's text, headings, links, images, title and description, its canonical and noindex, its address, and deleting, merging or redirecting it, whether the change goes through `posts`, `pages`, a revision restore, an Elementor document, or a block or template that shows on the page. Schema, the footer, page speed fixes and site-wide CSS carry on and need no check, and neither does creating a new page or post.

Before you show such a change:

1. **Read the setting:** `site_pages_lock(domain)`, with `locked` left out. It changes nothing and is open to every operator. `locked` false: show the change as usual.
2. **When `locked` is true, find whose page it is.** Compare addresses without `http` or `https`, `www.`, the last slash and letter case. The page is ours when one of these shows it:
   - `site_pages(domain)` lists its address with `written_for_you: true`; read the list to its last page;
   - `api_get("/domains/{domain}/funnel-pages", {"include_retired": true})` has an item with that `platform_url`, which covers a funnel page not crawled yet; while `total` is above the items read, read the next `page`;
   - `api_get("/domains/{domain}/publications", {"platform": "wordpress", "publication_type": "content", "include": "", "q": "{the post's title}"})` has an item whose `platform_post_id` is the post's id or whose `platform_url` is its address. For a question page send `publication_type` `faq`, for a resources page `feedtext`.

   Treat every other page as the customer's, one you cannot place included. A header, single or archive template that shows on such pages counts as theirs.
3. **For a page of the customer's, say so before you ask for the yes.** Write "This site's own pages are left unchanged", name the page and the proposed change, and ask whether to make it anyway. Without a yes, or with nobody there to answer (an unattended run), leave the change unwritten and say so.

The site-wide SEO settings `title_template.*`, `description_template.*`, `noindex.*` and `separator` (the `seo-fields` skill) change the site's own pages too. With `locked` true, give the same warning before a hand change to one, naming the setting; there is no page to place.

Inside a claimed job the lock may have been set after the plan was approved: before a `job_write` that changes the content of a customer's page, or a `title_template.*`, `description_template.*`, `noindex.*` or `separator` setting, give the same warning and wait for a yes.

## Upload a file

An upload is a write, so the steps above apply: show the person the file's address, the name and the alt text, and wait for their yes.

```
api_write("POST", "{wp}/media", confirm_path="{wp}/media",
          body={"confirm_route": "media",
                "body": {"source_url": "https://...", "alt_text": "...", "title": "..."}})
```

`source_url` is a public address that opens the file itself, not a page showing it. The answer holds the new item's `id` and its address on the site: use the id as a post's or page's `featured_media`, or the address in the content.

- Allowed: JPEG, PNG, GIF, WebP, PDF, MP4 and WebM, read from the file's own bytes. An image can be 10 MB, a PDF 20 MB, a video 64 MB; the site's own upload limit can be lower.
- Always give an image an `alt_text` that says what it shows.
- Prefer `source_url`. `file_base64` sends the file inline and is for small files that have no public address (5 MB at most).
- A large video can outlast the connector's 100 seconds. If no answer comes back, list the newest `media` before trying again, so the file is not uploaded twice.
- An uploaded file cannot be deleted from here (media has no trash), so check the address before sending.

## Site-wide CSS

`seo-toolkit/site-css` is one block of CSS that the site's plugin prints in the head of every page, after the theme's and the page builder's own CSS. It works on every theme: classic ones such as Hello Elementor, Astra or Divi, and block themes. Use it for a rule that must reach every page. `global-styles` only prints on block themes, so on a classic theme it is accepted and never shows.

1. **Read the block:** `api_get("{wp}/seo-toolkit/site-css")` answers `{"css": ..., "bytes": ...}`. Keep it: it is the undo.
2. **Show the change:** the rule you will add or change, and where it goes in the block. Wait for a clear yes.
3. **Send the whole block back**, every existing rule kept, with the change:

   ```
   api_write("PUT", "{wp}/seo-toolkit/site-css", confirm_path="{wp}/seo-toolkit/site-css",
             body={"confirm_route": "seo-toolkit/site-css", "body": {"css": "{the whole block}"}})
   ```

4. **Check it** on a post, the blog page and an archive, adding `?v=` and a new number to each address so a cache does not answer with the old page. If visitors still get the old page without `?v=`, use the `clear-cache` skill for one whole-site clear.

- The block cannot contain `<` (inside a CSS string, write `\3c`), and holds up to 65,536 bytes. Either refusal answers `data.status` 400, `code` `invalid_css`, and keeps the old block.
- Write selectors as the live page shows them. CADE's own article classes (`cade-…`) carry a per-site prefix on the page; the plugin renames `cade-` selectors in this block too, so either form matches.
- `""` clears the block. To undo, send back the block from step 1.

## FAQ status

CADE's FAQs are at `faqs` and `faqs/{id}`. Only their status changes here, to take one off the site or put it back; CADE itself writes, creates and removes them.

1. **Find it:** `api_get("{wp}/faqs", {"search": "...", "status": "publish,draft", "context": "edit", "_fields": "id,title,status,link"})`.
2. **Show the change:** the site, the question, its status now and the new one. Wait for a clear yes.
3. **Send it**, with `status` `draft` or `publish` and no other field:

   ```
   api_write("PUT", "{wp}/faqs/{id}", confirm_path="{wp}/faqs/{id}",
             body={"confirm_route": "faqs/{id}", "body": {"status": "draft"}})
   ```

4. **Check it:** read the FAQ back, then open its address with `?v=` and a new number. A draft answers 404. If visitors still get the page without `?v=`, use the `clear-cache` skill.

## FAQ address

`seo-toolkit/faq-base` is the address the site's FAQ pages sit under: `/cade-faq/{question}/` on a site that had FAQs before plugin 0.17.0, `/faq/{question}/` on a site that started after. Moving it changes the address of every FAQ on the site at once, so move it only when the person asks for it.

1. **Read it:** `api_get("{wp}/seo-toolkit/faq-base")` answers `{"slug": ..., "managed": ..., "free": [...]}`. `slug` is the base now, and the undo. `free` lists which of `faq` and `questions` nothing else on the site uses. `managed: false` means the legacy CADE AI plugin registers the FAQ pages: the base cannot move until that plugin is deactivated.
2. **Choose the base.** `faq` unless the person names another; on a Spanish site offer `preguntas`. One lowercase segment: letters, digits, hyphens.
3. **Show the change:** the site, the base now and the new one, and a FAQ's address before and after when the person gave one. Say that every FAQ address moves and the old ones forward. Wait for a clear yes.
4. **Send it:**

   ```
   api_write("PUT", "{wp}/seo-toolkit/faq-base", confirm_path="{wp}/seo-toolkit/faq-base",
             body={"confirm_route": "seo-toolkit/faq-base", "body": {"slug": "faq"}})
   ```

5. **Check it.** Open one FAQ at its new address (200) and at its old one (301 to the new), and `/{slug}/` itself, each with `?v=` and a new number. A 404 or the old page usually means a cache: clear it with the `clear-cache` skill.

- The old addresses answer 301 to the new ones, so links in published articles and on other sites keep landing. They are not rewritten.
- A page the site owner has exactly at the new base stays there: it shows at `/faq/` and the FAQs sit under it. The move is refused only when something else answers under the base (`faq_base_taken`).
- CADE re-reads the FAQ addresses in the same call, so its own records show the new base.
- On a cut-over site, run `footer_sync` afterwards so the footer's FAQ link is the new one.
- Search results keep the old addresses for a while and follow the 301; Search Console history for FAQ pages splits at the move.
- To undo, send the `slug` from step 1. The addresses in between then forward too.

## Blog address

`seo-toolkit/blog-base` (plugin 0.21.0 and later) puts our articles under one base: `/blog/{post}/`. Our articles are the site's posts that carry a `cadeID`: CADE, BRON and adopted posts. The client's own posts never move. The base is off (`""`) until someone sets it. A move changes the address of every one of our articles at once, and Search Console history splits at the old addresses, so move a site only when the person asks for it.

1. **Read it:** `api_get("{wp}/seo-toolkit/blog-base")` answers `{"slug": ..., "posts": ..., "index": ...}`. `slug` is the base now (`""` is off), and the undo. `posts` is how many published articles move; `index` is the address of a published page at `/{slug}/`, or null. Show the person both. Also take one of our articles' address before the move, from CADE's own list: `api_get("/domains/{domain}/publications", {"platform": "wordpress", "publication_type": "content", "status": "publish", "include": "", "per_page": 1})`, then `data.publications[0].platform_url`. Read it now: after the move CADE rewrites it.
2. **Choose the base.** `blog` unless the person names another. One lowercase segment: letters, digits, hyphens.
3. **Show the change:** the site, the base now and the new one, how many articles move, and that article's address before and after (after: `/{slug}/` and the same last segment). Say that the old addresses forward and that Search Console history splits there. Wait for a clear yes.
4. **Send it once, then read it back** with the GET from step 1; `slug` is the new base:

   ```
   api_write("PUT", "{wp}/seo-toolkit/blog-base", confirm_path="{wp}/seo-toolkit/blog-base",
             body={"confirm_route": "seo-toolkit/blog-base", "body": {"slug": "blog"}})
   ```

5. **Check the article from step 1.** Open its old address (301 to the new one) and the new one (200), each with `?v=` and a new number. On the new page, `<link rel="canonical">` and `og:url` must be the new address. Yoast's stored addresses are reset in the move, without its "SEO data optimization" notice; another SEO plugin (WPSSO, for one) can keep the old address in its own cache until it is purged there.
6. **Leave the rest to CADE, then clear the cache.** On an accepted write CADE queues a task that rewrites its stored article addresses, updates seo-service for BRON articles and runs link sync: do not run those yourself. On a BRON site it waits while that site's link sync runs. If the article list still shows an old address a few minutes later, send the same PUT again: it changes nothing on the site and retries CADE's update. Then make one whole-site clear with the `clear-cache` skill, since every page that lists or links an article changed.
7. **When `index` is null**, `/{slug}/` has no listing page: say so, and offer the dashboard's Blog archive switch (under Archive pages; it publishes a page at `/blog/`, so for another base change that page's slug to it) or a client page published at `/{slug}/`.

- The old addresses answer 301 to the new ones with the query string kept, so links in published articles and on other sites keep landing.
- A client page at `/{slug}/` stays there, with its pagination and feeds: the articles sit under it. Anything added under it later (a page, a category, another post type) keeps working unless it takes an article's exact name. The move is refused only when something else answers under the base (`blog_base_taken`) or the site is multilingual (`blog_base_multilingual`).
- An article renamed after the move forwards its old name under the base to the new one.
- An article published after the move gets its address under the base. Sending the base the site already has changes nothing.
- To undo, send the `slug` from step 1 (`""` turns the base off). The base's addresses then forward back too.

## Elementor pages and templates

A page built with Elementor keeps its layout in Elementor's own data, not in `content`: a write to `pages/{id}` changes nothing a visitor sees there. These routes change the layout through Elementor itself, which rebuilds the page's CSS on its next view.

1. **Find the document:** `api_get("{wp}/seo-toolkit/elementor/documents", {"search": "about"})` lists pages, posts and theme-builder templates, newest change first. Each item's `id` is the `{id}` of the steps below. `template_type` says which: `wp-page`, `wp-post`, `header`, `footer`, `single-post`, `archive`, `section`, and so on; filter with `{"type": "footer"}`. A post that is not listed is not built with Elementor: edit it through `posts` or `pages`.
2. **Read the page's builder:** `api_get("{wp}/seo-toolkit/page-builder", {"post": "{id}"})`, with the `id` from step 1, answers `page.builder` and `page.switched_off`. When `switched_off` is true, the builder's code is no longer active and the site shows the page's `content`: write nothing to the builder's data, and tell the person the page's builder is switched off. A `page.builder` other than `elementor` is not edited through these routes.

   This read is also the check for adding a section. When it answers `PLUGIN_ROUTE_MISSING`, the site's plugin is too old to add one: tell the person the plugin needs an update first (`PLUGIN_ROUTE_MISSING` under When CADE refuses says how), and send no `add`. A write of `changes` alone still goes on to step 3: the Elementor routes refuse a document Elementor no longer runs (`elementor_inactive`, `not_built_with_elementor`).
3. **Read the outline:** `api_get("{wp}/seo-toolkit/elementor/documents/{id}")` lists the elements in page order, each with `id`, `parent`, `type`, `widget` and a `summary` of its text, and the document's `version`. Find the element by its summary, then read its settings with `{"elements": "{element id},{element id}"}`.
4. **Show the change:** each element (by its summary), each setting, its current and new value, with the warning under The site's own pages when it applies. Wait for a clear yes.
5. **Send it** with the `version` from step 3:

   ```
   api_write("POST", "{wp}/seo-toolkit/elementor/documents/{id}",
             confirm_path="{wp}/seo-toolkit/elementor/documents/{id}",
             body={"confirm_route": "seo-toolkit/elementor/documents/{id}",
                   "body": {"version": "{version}", "changes": [{"id": "{element id}", "settings": {"title": "..."}}]}})
   ```

   To add a section instead, send `add` in the place of `changes`, or beside it:

   ```
   "body": {"version": "{version}", "add": [{"after": "{element id}", "heading": "...", "level": 2, "html": "<p>...</p>"}]}
   ```

   Before it, show the person the heading, the text and where the section goes (the section's `after` element by its summary: the new section follows the top-level element that holds it), and wait for a clear yes. Send `add` only when step 2's read did not answer `PLUGIN_ROUTE_MISSING`. After the write, check the answer holds `added`: without it, the section was not added (the plugin is too old for `add`; see the table under When CADE refuses). Then read the page as visitors get it, with `?v=` and a new number, and check the section is there. A PageSpeed fix job adds no section: its job is smaller pictures.

6. **Keep the answer.** `changed` holds each element's `previous` values: sending them back as `settings`, with the answer's new `version`, is the undo. Read the page back with `?v=` and a new number.

- Settings use Elementor's own names, as step 3 shows them: `title` on a heading, `editor` (HTML) on a text editor, `text` and `link` on a button, `image` on an image. Elementor 4 widgets (`e-heading`, `e-paragraph` and others) keep a setting as `{"$$type": ..., "value": ...}`: send that same shape back.
- Up to 50 changes in one write. A setting sent as `null` goes back to the widget's default. `add` takes up to 10 sections in one write, each with a `level` of 2 to 4 (2 when left out); `changes` and `add` together go in one save. A section can only be added to a page built with sections or containers (`unsupported_layout` otherwise). Elements cannot be moved or removed here, and a section is taken out in the Elementor editor in wp-admin: its History panel undoes the save.
- A `header`, `footer`, `single-post` or `archive` template shows on every page that uses it. Say so before changing one.
- `stale_version` means the document was saved since your read: read it again and redo the change on the new outline.
- Each save also leaves a WordPress revision, which Elementor's History panel in wp-admin can restore. `added` in the answer names the new sections; this route cannot remove them.
- On an Elementor Pro site at the full level, `elementor_snippet` (Pro's Custom Code) also exists. Prefer site-wide CSS for CSS: a snippet can carry scripts and needs display conditions set in wp-admin before it prints.

## Delete and undo

- A delete moves posts, pages, comments, reusable blocks and templates to the trash, and a widget to the inactive widgets. They can be restored in the WordPress dashboard.
- Media, categories, tags, menus, menu items and users have no trash, so WordPress refuses to delete them here. They are deleted in the WordPress dashboard.
- A plugin cannot be deleted here: deleting one removes its files for good, so CADE refuses it. Deactivate it instead with `status: inactive`, which can be undone.
- **Undo a post or page edit with its revisions.** List them with `api_get("{wp}/posts/{id}/revisions")` (or `pages/{id}/revisions`), show the person the version to go back to, and after their yes write its `title`, `content` and `excerpt` back to `posts/{id}`.

## What cannot be done here

- Application passwords, for any user.
- Changing the WordPress user that publishes the site's articles, or deactivating the plugin that publishes them (cade-seo, shown on sites as SEO Toolkit for WordPress).
- Deleting any plugin. Deactivate it instead.
- Changing the site address or the permalink structure: every published post would move, with nothing forwarding the old addresses. The structure stays as it is; only the FAQ and blog address bases above can move, and they forward.
- Routes outside wp/v2 other than `seo-toolkit/site-css`, `seo-toolkit/faq-base`, `seo-toolkit/blog-base`, `seo-toolkit/elementor/documents`, `seo-toolkit/page-builder`, `seo-toolkit/cache` (the `clear-cache` skill), `seo-toolkit/seo-fields` and `seo-toolkit/seo-settings` (the `seo-fields` skill), `seo-toolkit/indexing-diagnostics` (the `indexing-blockers` skill), such as the plugin's other routes or a shop or form plugin's. For CADE's own articles, terms, footer, link sync and schema, use the `cade`, `wp-migration` and `manual` skills.
- Moving or removing Elementor elements, and Elementor's global colours, fonts and site settings.
- Page speed. A site's PageSpeed scores and findings, and the plan for them, are the `fix-page-speed` skill's; do not improvise speed fixes from here.

## When CADE refuses

CADE answers with a code. Explain it and give the next step:

| Code | Means, and next step |
|---|---|
| `ROUTE_NOT_ALLOWED`, `ROUTE_NEVER_ALLOWED` | The route is not open. Offer the nearest open route, or the WordPress dashboard |
| `ACCESS_LEVEL_TOO_LOW` | The connection's `wordpress_access_level` does not open that group; `api_get("{wp}")` shows what it allows |
| `PROTECTED_USER`, `PROTECTED_PLUGIN` | The publishing user or plugin; not changeable here |
| `SETTING_NOT_ALLOWED` | The site address or permalink structure. The FAQ and blog bases move through their own routes above |
| `PARAMETER_NOT_ALLOWED` | `force`, `rest_route`, or a name starting with `_` other than `_fields` and `_embed`; or a FAQ write holding anything but `status` `publish` or `draft`. A write takes its values in `body` |
| `ROLE_REQUIRED` | On a site at the users level a new user needs `roles`, editor or below |
| `CONFIRMATION_MISMATCH` | `confirm_route` did not repeat the route. Nothing was sent |
| `BODY_TOO_LARGE` | Keep the body under 512,000 bytes |
| `UPLOAD_SOURCE_INVALID`, `UPLOAD_SOURCE_NOT_PUBLIC`, `UPLOAD_SOURCE_UNREACHABLE`, `UPLOAD_TOO_LARGE`, `UPLOAD_TYPE_NOT_ALLOWED` | The upload was refused before anything reached the site: fix the body, use a direct public address, a smaller file, or an allowed type |
| `CONNECTION_NOT_FOUND`, `NOT_A_WORDPRESS_CONNECTION` | Wrong connection id; list the domain's connections again |
| `SITE_RATE_LIMITED` | The site has had its 30 calls for this minute. Wait the `Retry-After` seconds; batch reads with `per_page` and `_fields` |
| `WORDPRESS_CONNECTION_REJECTED` | The site refused the stored credential (often a revoked application password). The connection needs fixing, not the request |
| `WORDPRESS_UNREACHABLE` | A firewall, a challenge page or a slow host. On a read, try again in a few minutes; on a write, read the item first |
| `PLUGIN_ROUTE_MISSING` | The site's plugin is too old for that `seo-toolkit/` route (older CADE answered `data.status` 404 `rest_no_route`). Update it: `api_get("/domains/{domain}/platform-connections")` for the connection id, then `api_write("POST", "/domains/{domain}/platform-connections/{id}/plugin-update", same path)`. A 409 "predates remote updates" means it must be updated once by hand in wp-admin |

A WordPress error comes back with WordPress's own status and message inside `body`: explain it from the table in the content reference. The `seo-toolkit/` routes answer the same way, with `body` `{"error": ..., "code": ...}`:

| `code` | Means, and next step |
|---|---|
| `invalid_css` | The block has a `<` or is over 65,536 bytes; the old block is kept |
| `invalid_slug` | The FAQ or blog base must be one lowercase segment of letters, digits and hyphens (`""` turns the blog base off) |
| `faq_base_taken` (`data.status` 409) | Something else answers under that base; `error` names it: another post type or taxonomy, a page with pages under it, or a published post at that address. Never move or delete what is there: offer another base from `free`, or one the person names |
| `faq_base_unmanaged` (`data.status` 409) | The legacy CADE AI plugin registers the FAQ pages. The base stays until that plugin is deactivated |
| `blog_base_multilingual` (`data.status` 409) | Polylang, WPML, TranslatePress or Weglot serves the site in several languages; the base is not built for their language prefixes. It stays off (turning it off is always accepted) |
| `blog_base_plain_permalinks` (`data.status` 409) | The site uses plain or `/index.php/` permalinks, so posts have no address a base can go in front of. The structure is not changed from here: the base stays off |
| `blog_base_in_structure` (`data.status` 409) | The permalink structure already starts with `/{slug}/`: every post lives there and nothing moves |
| `blog_base_taken` (`data.status` 409) | Something else answers under that base; `error` names it: a page at `/{slug}/` with pages under it, another post type or taxonomy, a post that is not a page at `/{slug}/`, the FAQ or Resources base, a `wp-` prefix, another site of the network at that path (main site of a WordPress network), or under a `/%category%/` structure a top-level category of that name. Never move or delete what is there: offer another base, or one the person names |
| `rest_no_route` (`data.status` 404, or CADE's `PLUGIN_ROUTE_MISSING`) on `seo-toolkit/blog-base` | The site's plugin is older than 0.21.0: update it with `plugin-update`, as under `PLUGIN_ROUTE_MISSING` above |
| `elementor_inactive` | Elementor is not active on the site: use `pages`, `posts` or site-wide CSS |
| `not_built_with_elementor` | Edit the post through `posts` or `pages` |
| `not_found` | No post has this id: list the documents again |
| `stale_version` | Saved since your read: read the outline again |
| `unknown_element`, `invalid_changes` | Use element ids from the outline, for `after` too; 1 to 50 changes, each `{"id", "settings"}`; 1 to 10 sections, each `{"after", "heading", "level", "html"}` |
| `unsupported_layout` | The page's top-level elements are neither sections nor containers: no section is added; tell the person |
| `markup_removed` (`data.status` 422) | WordPress removes the tags `error` names from added text (a `script`, `style` or `iframe`, for one), or the words between a `<` and a `>`: nothing was saved. Send the section again without those tags, or with "less than" and "more than" written out, after showing the person the new text |
| `rest_missing_callback_param` (`data.status` 400) naming `changes`, after an `add` | The site's plugin is too old to add a section: nothing was saved. Tell the person it needs an update (`plugin-update`, as under `PLUGIN_ROUTE_MISSING`). A write of `changes` alone still works |
| A `200` without `added` after a write that sent `add` | The plugin is too old for `add`: the `changes` were saved, the section was not added. Tell the person it was not added and that the plugin needs an update (`plugin-update`, as under `PLUGIN_ROUTE_MISSING`) |
| `not_editable` | Elementor would not let CADE's WordPress user save the document; it needs a look in wp-admin |

## Never

- Send a write the person has not approved in this conversation (or, inside an Assistant audit job, in its approved plan), or more than the change they approved.
- Guess an id: read it from the site first.
- Change an administrator account, or install or deactivate a plugin, without saying what it means for the site.
