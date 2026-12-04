# WordPress REST routes: content and site configuration

Every route here is under `wp/v2` and goes at the end of the CADE path in SKILL.md without that prefix: `posts/412`, not `/wp-json/wp/v2/posts/412`. `{id}` stands for a number, `{slug}` for a short name.

A route that is not in this file or in `users-plugins-themes.md` is not open here, whatever WordPress itself offers. Routes from other plugins (shops, forms, SEO plugins) are never open.

## Reading

Query values go in `params`, never in the route.

| Parameter | What it does |
|---|---|
| `context` | `view` (default) or `edit`. `edit` adds raw content and private fields; use it before changing an item |
| `_fields` | Comma-separated fields to return, e.g. `id,title,status,link`. Keeps answers small |
| `_embed` | `1`, or names such as `author,wp:term`, to include linked items in one answer |
| `page`, `per_page` | Pagination. `per_page` is 10 by default and 100 at most |
| `search` | Full-text search |
| `orderby`, `order` | Sort field, and `asc` or `desc` |
| `include`, `exclude` | Only, or all but, these ids |
| `status` | Filter by status; non-public statuses need `context=edit` |

A list answer carries `total` and `total_pages`. A long answer is cut and says `truncated: true`: ask again with `_fields` or a smaller `per_page`.

## Writing

The body is JSON with only the fields to change. Updates use `POST` or `PUT` on the item's route. WordPress answers with the whole item as it now stands.

Errors come back as WordPress's own `{"code", "message", "data": {"status"}}`:

| Status | Code | Means |
|---|---|---|
| 400 | `rest_invalid_param` | A field or value is not valid; the message names it |
| 401 | `rest_not_logged_in` | The site did not accept the stored connection |
| 403 | `rest_forbidden` | The connection's WordPress user may not do this |
| 404 | `rest_no_route` | No such route or item |
| 501 | `rest_trash_not_supported` | This kind of item has no trash; see "Deleting" |

## Deleting

CADE never asks WordPress to delete anything for good.

| Item | A delete here |
|---|---|
| Posts, pages, comments, reusable blocks, templates | Moves it to the trash. It can be restored in the WordPress dashboard |
| Widgets | Moves it to the inactive widgets |
| Media, categories, tags, menus, menu items, revisions | Refused by WordPress with 501: these have no trash. Deleting them is done in the WordPress dashboard |
| Plugins | Refused by CADE: a plugin has no trash. Deactivate it instead, as `users-plugins-themes.md` explains |

## Content

### Posts

Routes: `posts`, `posts/{id}`.

| Field | Notes |
|---|---|
| `id`, `link`, `modified` | Read only |
| `title`, `content`, `excerpt` | Objects with `rendered`; `raw` too under `context=edit`. Write them as plain strings |
| `status` | `publish`, `future`, `draft`, `pending`, `private` |
| `date` | Publish date in the site's timezone. A future date with `status: future` schedules the post |
| `slug` | The last part of the address |
| `author` | User id |
| `featured_media` | Media id of the featured image |
| `categories`, `tags` | Arrays of term ids |
| `comment_status`, `ping_status` | `open` or `closed` |
| `sticky` | Pinned to the top of the blog |
| `template` | The theme template file |
| `meta` | Custom fields the site exposes |

List filters: `categories`, `tags`, `author`, `after`, `before`, `modified_after`, `slug`, `sticky`.

### Pages

Routes: `pages`, `pages/{id}`. The same fields as posts, plus `parent` (parent page id) and `menu_order`, and without `categories`, `tags`, `sticky` and `format`. List filters add `parent`.

### Revisions and autosaves

Routes: `{type}/{id}/revisions`, `{type}/{id}/revisions/{revision_id}`, `{type}/{id}/autosaves`, `{type}/{id}/autosaves/{autosave_id}`, where `{type}` is `posts`, `pages`, `blocks` or `menu-items`.

Revisions are read only. To restore one, read it, then write its `title`, `content` and `excerpt` back to the item itself (`posts/{id}`). WordPress then keeps the current text as a revision too, so the restore can itself be undone.

### Media

Routes: `media`, `media/{id}`, `media/{id}/edit`.

| Field | Notes |
|---|---|
| `title`, `caption`, `description` | Objects with `rendered` and `raw`; write plain strings |
| `alt_text` | The image's alternative text |
| `source_url`, `media_type`, `mime_type`, `media_details` | Read only: the file address, type and sizes |
| `post` | The post the file is attached to |

Upload a new file with `POST media` and a body that names it: `source_url` (a public http or https address that opens the file itself) or `file_base64` (the file inline, 5 MB at most), with an optional `filename` and the fields above (`title`, `alt_text`, `caption`, `description`, `post`). The file must be a JPEG, PNG, GIF, WebP, PDF, MP4 or WebM: the type is read from the file itself, so an SVG or a renamed file is refused. An image can be 10 MB, a PDF 20 MB, a video 64 MB; the site's own upload limit can be lower. The answer is the new media item: use its `id` as `featured_media`, or its `source_url` in content. A file cannot be replaced: upload a new one and point the post at it. `media/{id}/edit` crops, rotates or flips an image and saves a new copy.

List filters: `media_type` (`image`, `video`, `text`, `application`, `audio`), `mime_type`, `parent`.

### Categories and tags

Routes: `categories`, `categories/{id}`, `tags`, `tags/{id}`.

Fields: `name` (the only one needed to create), `slug`, `description`, `parent` (categories only), `count` (read only). List filters: `search`, `hide_empty`, `parent`, `post`, `slug`.

### Taxonomies, post types and statuses

Read only: `taxonomies`, `taxonomies/{slug}`, `types`, `types/{slug}`, `statuses`, `statuses/{slug}`. Use them to learn which custom types and taxonomies a site has.

### Comments

Routes: `comments`, `comments/{id}`.

Fields: `post`, `parent`, `author_name`, `author_email` (edit context), `content`, `status` (`approve`, `hold`, `spam`, `trash`). Moderating is an update of `status`. List filters: `post`, `status`, `search`, `after`, `before`.

### Search

Route: `search`, with `search` (required), `type` (`post`, `term`, `post-format`) and `subtype` (a post type or taxonomy). Answers `id`, `title`, `url`, `type`, `subtype`.

### Reusable blocks and patterns

Routes: `blocks`, `blocks/{id}` (reusable blocks, also called synced patterns), and read-only `block-patterns/patterns` and `block-patterns/categories`.

### Menus

| Route | Holds |
|---|---|
| `menus`, `menus/{id}` | A menu: `name`, `slug`, `description`, `locations` (location names), `auto_add` |
| `menu-items`, `menu-items/{id}` | One link: `title`, `url`, `menus` (menu id), `parent` (item id), `menu_order`, `type` (`custom`, `post_type`, `taxonomy`), `object` and `object_id` for a link to a page, post or term, `status` |
| `menu-locations`, `menu-locations/{slug}` | Read only: the theme's menu places and the menu id in each |

To add a link, create a menu item with `menus` set to the menu id; for a page, set `type: post_type`, `object: page` and `object_id`. Read the menu's items first (`menu-items` with `params: {"menus": id}`) to choose `menu_order` and `parent`. Block themes keep their menus in navigation blocks instead; those are edited in the site editor.

## Site configuration

### Settings

Route: `settings`. Read it first: the answer lists every setting the site exposes.

| Field | Notes |
|---|---|
| `title`, `description` | Site title and tagline |
| `email` | The admin email |
| `timezone`, `date_format`, `time_format`, `start_of_week`, `language` | Formats and locale |
| `show_on_front`, `page_on_front`, `page_for_posts` | Home page shows latest posts or a page; which pages |
| `posts_per_page` | Posts per blog page |
| `default_category`, `default_post_format`, `default_comment_status`, `default_ping_status` | Defaults for new posts |

The site address (`url`, `home`) and the permalink structure cannot be changed here. The bases the FAQ pages and our articles sit under can move: see "FAQ address" and "Blog address" in the skill.

### Widgets and sidebars

| Route | Holds |
|---|---|
| `sidebars`, `sidebars/{id}` | A widget area: `id`, `name`, `widgets` (widget ids in order). Updating `widgets` reorders or moves them |
| `widgets`, `widgets/{id}` | One widget: `id_base`, `sidebar`, `instance` |
| `widget-types`, `widget-types/{id_base}` | Read only: the widget kinds. `widget-types/{id_base}/encode` and `.../render` preview a widget |

### Templates and template parts (block themes)

Routes: `templates`, `templates/lookup`, `templates/{id}`, `template-parts`, `template-parts/{id}`, and their `revisions` and `autosaves`. A template id is `{theme}//{slug}`, for example `twentytwentyfour//home`. Fields: `title`, `content` (block markup), `status`. Deleting a changed template moves the change to the trash and the theme's own version shows again.

### Global styles

WordPress prints global styles only on a block theme (`is_block_theme` on the active theme). On a classic theme, such as Hello Elementor or Astra, a write here is accepted and never reaches the page: use site-wide CSS (`seo-toolkit/site-css`, in the skill) instead.

Routes: `global-styles/{id}`, its `revisions`, and read-only `global-styles/themes/{stylesheet}` and `.../variations`. The site's own styles id is in the active theme's links (`themes` with `params: {"status": "active"}`, which needs the plugins and themes group; see `users-plugins-themes.md`). Fields: `styles`, `settings`.

### Block types and rendering

Read only: `block-types`, `block-types/{namespace}`, `block-types/{namespace}/{name}`. `block-renderer/{namespace}/{name}` renders a dynamic block for a preview.
