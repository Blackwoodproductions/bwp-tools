---
name: manage
description: Manage a CADE domain's WordPress site through its stored connection - read and change posts, pages, media (with image, PDF and video uploads), menus, categories, comments, widgets, templates and settings, and where the site's access level allows it, users, plugins and themes. Reads are open to every operator; writes are for cade-mcp admins and are shown to the person and sent only after their yes. Use for "edit the about page on {domain}", "add a link to the menu on {domain}", "change the site title", "which plugins are active on {domain}", "restore the previous version of a post", "draft a new page on {domain}", "upload this image to {domain}", "set the featured image".
---

# WordPress management

CADE forwards one WordPress REST call under the site's `wp/v2` with the connection's stored credential. You reach it through the cade-mcp tools `api_get` and `api_write`. A read changes nothing. A write changes the live site at once, for every visitor.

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
2. **Show the change.** Name the site, the method, the route, and each field with its current and new value. For long text, show the changed passage, not the whole page.
3. **Wait for a clear yes.** A yes to an earlier change does not cover this one. Asking for a change is not a yes to the exact values you chose.
4. **Send it:**

   ```
   api_write(method, "{wp}/{route}", confirm_path="{wp}/{route}",
             body={"confirm_route": "{route}", "body": {the fields that change}})
   ```

   `method` is POST (create, or update), PUT (update) or DELETE; PATCH is not a route here. `confirm_path` repeats the path and `confirm_route` repeats the WordPress route, both exactly. A DELETE also takes `destructive=true`, and its body is only `{"confirm_route": "{route}"}`. A write is sent once and never retried, and is audited with your email.
5. **Read it back** and tell the person what the site now shows, with the page address.

If no answer comes back from a write, the change may or may not have been made: read the item before trying again.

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

## Delete and undo

- A delete moves posts, pages, comments, reusable blocks and templates to the trash, and a widget to the inactive widgets. They can be restored in the WordPress dashboard.
- Media, categories, tags, menus, menu items and users have no trash, so WordPress refuses to delete them here. They are deleted in the WordPress dashboard.
- A plugin cannot be deleted here: deleting one removes its files for good, so CADE refuses it. Deactivate it instead with `status: inactive`, which can be undone.
- **Undo a post or page edit with its revisions.** List them with `api_get("{wp}/posts/{id}/revisions")` (or `pages/{id}/revisions`), show the person the version to go back to, and after their yes write its `title`, `content` and `excerpt` back to `posts/{id}`.

## What cannot be done here

- Application passwords, for any user.
- Changing the WordPress user that publishes the site's articles, or deactivating the plugin that publishes them (cade-seo, shown on sites as SEO Toolkit for WordPress).
- Deleting any plugin. Deactivate it instead.
- Changing the site address or the permalink structure: every published article would move.
- Routes outside wp/v2, such as the cade-seo plugin's own routes or a shop or form plugin's. For CADE's own articles, terms, footer, link sync and schema, use the `cade`, `wp-migration` and `manual` skills.

## When CADE refuses

CADE answers with a code. Explain it and give the next step:

| Code | Means, and next step |
|---|---|
| `ROUTE_NOT_ALLOWED`, `ROUTE_NEVER_ALLOWED` | The route is not open. Offer the nearest open route, or the WordPress dashboard |
| `ACCESS_LEVEL_TOO_LOW` | The connection's `wordpress_access_level` does not open that group; `api_get("{wp}")` shows what it allows |
| `PROTECTED_USER`, `PROTECTED_PLUGIN` | The publishing user or plugin; not changeable here |
| `SETTING_NOT_ALLOWED` | The site address or permalink structure |
| `PARAMETER_NOT_ALLOWED` | `force`, `rest_route`, or a name starting with `_` other than `_fields` and `_embed`. A write takes its values in `body` |
| `ROLE_REQUIRED` | On a site at the users level a new user needs `roles`, editor or below |
| `CONFIRMATION_MISMATCH` | `confirm_route` did not repeat the route. Nothing was sent |
| `BODY_TOO_LARGE` | Keep the body under 512,000 bytes |
| `UPLOAD_SOURCE_INVALID`, `UPLOAD_SOURCE_NOT_PUBLIC`, `UPLOAD_SOURCE_UNREACHABLE`, `UPLOAD_TOO_LARGE`, `UPLOAD_TYPE_NOT_ALLOWED` | The upload was refused before anything reached the site: fix the body, use a direct public address, a smaller file, or an allowed type |
| `CONNECTION_NOT_FOUND`, `NOT_A_WORDPRESS_CONNECTION` | Wrong connection id; list the domain's connections again |
| `SITE_RATE_LIMITED` | The site has had its 30 calls for this minute. Wait the `Retry-After` seconds; batch reads with `per_page` and `_fields` |
| `WORDPRESS_CONNECTION_REJECTED` | The site refused the stored credential (often a revoked application password). The connection needs fixing, not the request |
| `WORDPRESS_UNREACHABLE` | A firewall, a challenge page or a slow host. On a read, try again in a few minutes; on a write, read the item first |

A WordPress error comes back with WordPress's own status and message inside `body`: explain it from the table in the content reference.

## Never

- Send a write the person has not approved in this conversation, or more than the change they approved.
- Guess an id: read it from the site first.
- Change an administrator account, or install or deactivate a plugin, without saying what it means for the site.
