# WordPress REST routes: users, plugins and themes

Load this file only when the person asks for user, plugin or theme work. The route rules, parameters and errors in `content-and-configuration.md` apply here too.

Each site has an access level, shown by the access read in SKILL.md (the connection's `wordpress_access_level`):

| Level | Users | Plugins and themes |
|---|---|---|
| Full | Any role | Yes |
| Users | Up to the editor role | No |
| Content | No | No |

These changes reach furthest. An administrator account or a new plugin can change anything on the site, so say that plainly before asking for the yes.

## Users

Routes: `users`, `users/{id}`, and `users/me` to read only.

| Field | Notes |
|---|---|
| `id`, `link`, `avatar_urls`, `registered_date` | Read only |
| `username` | Set at creation; cannot be changed afterwards |
| `name`, `first_name`, `last_name`, `nickname`, `description`, `url` | Profile |
| `email` | Needs `context=edit` to read |
| `roles` | An array: `subscriber`, `contributor`, `author`, `editor`, `administrator`, or a role a plugin adds |
| `password` | Write only; never returned |
| `locale` | e.g. `en_US` |

- **List:** `users` with `params` such as `{"context": "edit", "roles": "editor", "search": "jane"}`. `who: authors` lists users who can publish.
- **Create:** `POST users` with `username`, `email`, `password` and `roles`. On a site at the Users level, `roles` is required and must be editor or below. Do not count on WordPress emailing the new user: tell the person to pass the password on safely, or to have the new user reset it from the login page.
- **Change a role or profile:** `POST users/{id}` with only the fields that change.
- **Remove a user:** not possible here. WordPress only removes users for good, and CADE never asks for that. The person can lower the user's role to subscriber here, or remove the user in the WordPress dashboard.
- The WordPress user that publishes the site's articles cannot be changed from here, and neither can `users/me`.
- Application passwords are never open, for any user.

## Plugins

Routes: `plugins`, `plugins/{plugin}`. A plugin is named by its folder and main file without `.php`, for example `akismet/akismet`.

| Field | Notes |
|---|---|
| `plugin` | The name used in the route |
| `status` | `active` or `inactive` (`network-active` on a multisite network) |
| `name`, `version`, `author`, `description`, `plugin_uri` | Read only |
| `requires_wp`, `requires_php` | Minimum versions |

- **List:** `plugins`, with `params: {"status": "active"}` or `{"search": "cache"}`.
- **Install from the WordPress plugin directory:** `POST plugins` with `{"slug": "akismet"}`, and `"status": "active"` to activate it at once. Only plugins in the public directory can be installed this way.
- **Activate or deactivate:** `POST plugins/{plugin}` with `{"status": "active"}` or `{"status": "inactive"}`.
- **Delete:** refused, at every access level. Plugins have no trash, so `DELETE plugins/{plugin}` would **remove the plugin's files for good**, and CADE never sends it. Deactivate the plugin instead (`POST plugins/{plugin}` with `{"status": "inactive"}`): its files stay and it can be activated again. If it must go for good, the person deletes it in the WordPress dashboard under Plugins.
- The plugin that publishes the site's articles (cade-seo, shown on sites as SEO Toolkit for WordPress) cannot be deactivated from here either.

## Themes

Routes: `themes`, `themes/{stylesheet}`. Read only: CADE cannot install, switch or delete a theme. The person does that in the WordPress dashboard under Appearance.

| Field | Notes |
|---|---|
| `stylesheet` | The theme's folder name, used in the route |
| `template` | The parent theme, for a child theme |
| `status` | `active` or `inactive` |
| `name`, `version`, `author`, `description` | Read only |
| `is_block_theme` | True for a block theme, edited through templates and global styles |

`themes` with `params: {"status": "active"}` returns the active theme. Its links carry the id of the site's own global styles, which `content-and-configuration.md` explains.
