---
name: setup
description: Set up a CADE domain's WordPress publishing from a domain, the site address, a WordPress username and an application password sent by one-time link, the way the dashboard's Publishing setup does - save and verify the connection, get the SEO plugin installed, fill the organization when it is missing, write the homepage's Organization schema, add authors (a new WordPress user or a linked existing one) with their profile pages and Person schema, and finish with a health check and the readiness verdict. Also change a connection's login, update an author's details everywhere they show, or remove a connection, author or profile. Reads and checks for every operator; writes for cade-mcp admins, each shown first and sent after the person types the domain. Use for "connect {domain} to WordPress", "set up publishing for {domain}", "here is the app password for {domain}", "add an author to {domain}", "update the author bio on {domain}", "fix the organization schema on {domain}", "is {domain} ready to publish".
---

# wordpress: setup

**Prod only. These tools write to prod CADE and to the client's live WordPress site.** Never act beyond what the person asked; one write per confirmation.

## The login

- The person gives four things: the domain, the site address, the WordPress username and an application password.
- The username is the **login or email** of an **Administrator** (Users > Profile shows it). A display name or author slug fails with "Platform authentication failed". Health checks need pages, posts and media; the plugin's schema writes and new author users need an Administrator.
- An application password is made under Users > Profile > Application Passwords, named "CADE SEO". It is not the person's own password: if they give one that looks like a normal password, ask for an application password instead.
- **The password never goes through the chat**, so don't ask for it there. The real `wordpress_connect` leaves `application_password` out and answers a `password_link` (one use, 15 minutes); the password reaches CADE through it:
  - **With a shell and the password in a file (Claude Code):** never open, print or search the password column. To see the file's sites, run `python3 <skill-dir>/scripts/send_password.py {file}`: it lists each row's `domain`, `site_url` and `username` by column name, never the password. Run `python3 <skill-dir>/scripts/send_password.py {password_link} {file} {domain}`: the file needs the columns `domain` and `app_pass`, one row for the domain. It prints the new connection (`connection_id`, `site_url`, `status`) or why it failed, never the password.
  - **Without a shell, or without a file (claude.ai, Desktop chat):** give the person the link: "open this within 15 minutes and paste the application password". When they say it's done, `setup_status` gives the connection `id`.
  - The link only stores the password: CADE doesn't try it, so a typo still answers connected, and step 3's `connection_check` is the proof. A 401 there means a fresh password through a new link (the same real call with the `connection_id`).
  - A write CADE refuses keeps the link open for another try until it expires; after that, the same real call gives a new one.
- If the person pastes the password into the chat anyway, pass it as `application_password` in the real call: it is already in the conversation. **Never repeat it, show it, store it, or put it in any other tool, file or note.** The tool masks it in the dry run and keeps it out of the audit.

## Before a write

- Every write first runs with `dry_run=true` (the tools that have it): show what would change.
- The person **types the domain** to confirm. Pass exactly what they typed as `confirm_domain`; never fill it in yourself.
- Only admins (`CADE_MCP_ADMINS`) may write. Anyone else gets "ask an admin": relay it and stop. Reads, `connection_check` and `schema_check` are open to every operator.
- A refusal starting `CADE <status>:` is CADE's own message: explain it and fix the input. Anything else is the connector refusing, with "nothing was sent": relay it.

## The runbook

| # | Step | How | Done when |
|---|---|---|---|
| 1 | Facts | `setup_status(domain)`. | A 404 means CADE doesn't know the domain: stop and say so. A `hosted` connection: stop, a domain has one platform. A `wordpress` one already: say so, then go to step 3, or step 2 with its `connection_id` when the person brought a new login or address. |
| 2 | Connect | `wordpress_connect(domain, confirm_domain, site_url, username)` dry run, show it, the person types the domain, then the same call with `dry_run=false`. It answers `password_link`: the password goes through it ("The login"). | The script's answer, or `setup_status` once the person says it's done, carries the connection `id`. |
| 3 | Check | `connection_check(domain, connection_id)`. | `status` is `healthy` and `checks.cade_seo_installed.passed` is true. Otherwise see "When the check fails". |
| 4 | Organization | Read `organization` from `setup_status`. Null, or no `name`: ask for the details (below). Name set but no telephone, address or logo: ask whether to add them. `organization_save` dry run, typed domain, save. | `organization.name` is set. |
| 5 | Homepage schema | `schema_inject(domain, confirm_domain, "homepage", connection_id)`. | `schema_found` is true. |
| 6 | Authors | Ask whether to attach authors (the byline articles carry). No: skip to 8; the site can publish, but readiness stays short of complete. Yes: "Adding an author". | Each author has a profile with a page. |
| 7 | Profile schema | `schema_inject(domain, confirm_domain, "profile_page", profile_id)` for each new profile. | Each answers `schema_found` true. |
| 8 | Verify | `connection_check`, then `setup_status`. Show a short table: connection, plugin, organization, homepage schema, each author's profile and schema, and `readiness.ready`. | `ready` is true, or the person accepts what is left. |

### Organization details

Ask for what is missing, in one message: business name, phone, street, city, region or state, postal code, country (two-letter code), logo URL, a one- or two-sentence description, and the business's profile links (Google Business Profile, Facebook, Yelp and the like, as `directories` `[{"url": ..., "platform": ...}]`). Founding date (`YYYY-MM-DD`) and area served are optional. Send only what the person gave; never invent a value. `schema_preview(domain, "organization")` shows the JSON-LD before or after.

If the site's SEO plugin (Yoast, Rank Math, All in One SEO) prints its own Organization, the homepage carries two. Say so; the `seo-fields` skill reads and changes the plugin's side.

### Adding an author

1. `setup_status` lists the domain's authors. Reuse one the person names; otherwise ask for first name, last name, email, job title and a short bio, and optionally a photo URL, website and profile links (`socials` `[{"platform": ..., "url": ...}]`). `author_save` dry run, typed domain, save. A refusal naming another author's email means that author exists: use it.
2. `site_users(domain, connection_id)`. A user with the author's email is the author's own account: link it. Otherwise CADE creates a new WordPress user (role subscriber, named after the author's slug). Say which it will be; `author_profile_create` refuses a create when WordPress already has that email or name and names the `link_user_id` to use.
3. `author_profile_create(domain, confirm_domain, connection_id, author_id, link_user_id, make_default)` dry run, typed domain, then for real. Ask which author is the default byline when there are several; the first profile on a connection is the default anyway.
4. Read `page.total_failed`: 0 means the profile page exists. A failure almost always means the SEO plugin is missing or old: fix that, then `profile_pages_create(domain, confirm_domain, connection_id, profile_id)`.

The connection's own login account cannot be an author: CADE refuses to link it. Use a separate user.

## When the check fails

| Seen | Meaning | Next |
|---|---|---|
| `CADE 502: Platform authentication failed` or a 401 | Wrong username or application password, a revoked password, or a security plugin blocking the REST API | Ask for the login (not the display name) and a fresh application password, in the file or through the link; `wordpress_connect` with the `connection_id`, as in "The login". If it still fails, ask whether a security plugin (Wordfence, Sucuri, iThemes) blocks application passwords |
| `CADE 502: Platform unreachable` | Wrong address, site down, or a firewall blocking CADE | Check the address opens in a browser; then the host's firewall |
| A check fails on pages, posts or media | The user lacks Editor or Administrator rights, or uploads are blocked | Ask for an Administrator's login |
| `cade_seo_installed` not passed | The SEO plugin isn't installed or active | The person downloads the plugin zip from the dashboard's Publishing setup page and uploads it under Plugins > Add New > Upload Plugin, then activates it. When they say it's done, `plugin_status` until `installed` is true, then `connection_check` |
| The plugin is installed but old | It predates the routes setup needs | `plugin_update(domain, confirm_domain, connection_id)` after a yes; a 409 "predates remote updates" means a manual upload |

## Changing what is there

- **A new login or address:** `wordpress_connect` with the `connection_id` (the password through a new link, as in "The login"), then `connection_check`.
- **The organization:** `organization_save`, then `schema_inject` homepage again (nothing re-injects by itself).
- **An author's details:** CADE's page has no update, so do all four, each confirmed:
  1. `author_save` with the `author_id` (the source for the schema and the page);
  2. `author_profile_update` for the WordPress user's name, email, bio or website;
  3. rebuild the page: `setup_delete(part="profile_page", target_id=page id, connection_id)` then `profile_pages_create` with the `profile_id` (the address stays the same);
  4. `schema_inject` profile_page.
- **The default byline:** `default_set(domain, confirm_domain, connection_id, profile_id)`.

## Removing

`setup_delete` needs `destructive=true` and a separate yes for each item, after saying exactly what goes:

- `author_profile` **deletes the WordPress user and its profile page**. Its posts go to `reassign_to`, another author profile's WordPress user id on the same connection (`platform_data.user_id`); without one WordPress decides.
- `author` is refused while the author still has a profile.
- `connection` removes CADE's connection only: WordPress users and profile pages it made stay on the site.
- `schema_homepage` / `schema_profile_page` remove the injected JSON-LD.

## Never

- Ask for the application password in the chat, or for the person's own WordPress password. Repeat, print or store an application password.
- Open, print or search a file's password column, or send a `password_link` anywhere but to the person or `send_password.py`.
- Create a second WordPress connection on a domain: change the one there.
- Use `api_write` on these routes: the setup tools are the gated path.
- Invent organization or author details, or reuse another site's.
- Delete anything the person didn't name.
