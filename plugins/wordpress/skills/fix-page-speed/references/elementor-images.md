# Elementor images: where one sits, how to read it, what the copy must be

Read this before you write a PageSpeed fixes job's plan, and again before its `fixes` stage.

## Reading

- **The outline** of a page: `api_get("{wp}/seo-toolkit/elementor/documents/{id}")`. It answers `version` and
  `elements`, each with `id`, `parent`, `depth`, `type`, `widget` and `summary`. `{id}` is the page's post id.
- **Settings:** the same call with `{"elements": "a,b,..."}`, at most 20 ids a call. The settings come only for the
  ids you name; the answer carries the whole outline as well.
- **Media items:** `api_get("{wp}/media", {"include": "1,2,...", "per_page": 10, "_fields":
  "id,mime_type,source_url,media_details,alt_text"})`, ten at a time. An item's size in bytes is
  `media_details.filesize`; its `full` size carries none.
- **A read marked `truncated` means no item and no write for that page.** Say so; do not work from the part you got.
- **CADE allows 30 calls a minute to a site.** `SITE_RATE_LIMITED` says "Try again in N seconds": wait that long, then
  send the same call.

| The outline read answers | Then |
|---|---|
| `not_built_with_elementor`, `elementor_inactive` | The page's images are in its content: "needs a person", "content images come in a later version" |
| `PLUGIN_ROUTE_MISSING` | "Needs a person": update the site's plugin first |

## Where an image sits

This version changes an image in these three places and nowhere else:

| Kind | `type` or `widget` | Setting |
|---|---|---|
| Image widget | widget `image` | `image` |
| Background | type `container`, `section` or `column` | `background_image`, only when `background_background` is `"classic"` |
| Overlay | the same | `background_overlay_image`, only when `background_overlay_background` is `"classic"` |

**Any other place an image sits is "needs a person", with the element named.** That is every other widget (image
boxes, galleries, carousels, sliders, a theme's or an add-on's widgets), tablet and phone backgrounds, hover and
slideshow backgrounds, any setting an add-on puts on a container, and header and footer templates.

An image setting is an object such as `{"id": 42985, "url": "https://…/photo.jpg", "alt": "", "source": "library",
"size": ""}`. Some have only `id` and `url`.

- **An image is there only when its `url` is filled.** Unset reads as `{"id": "", "url": ""}`, as `[]`, or the key is
  missing.
- **An element's id is unique only within its page.** Cloned pages share every element id. Always name the page and
  the element.
- **A setting is replaced whole.** To change an image, send the object back exactly as you read it with `id` and `url`
  replaced, whatever other keys it has.

## Which images become items

All of these must hold. One that does not is left out, or is "needs a person" where the list says so.

- The media item is a JPEG or a PNG (`mime_type`).
- It is from the media library: the setting's `id` is filled.
- It is served from the job's domain, the connection's site address, or a subdomain of either.
- `media_details.filesize` is 50,000 or more. An item with no `filesize` is left out.
- The setting's `url` is the media item's `source_url`. If not, the file was edited in WordPress since: "needs a
  person".
- Its `alt_text` is not very long. Over about 1,000 characters, CADE may refuse the upload that copies it: "needs a
  person", "its alt text is too long for the job's upload".
- It is shown: neither the element nor any ancestor has all three of `hide_desktop`, `hide_tablet` and `hide_mobile`
  filled.
- The element's settings have no `__dynamic__` entry for this setting.

**How many.** Per page, at most the `item_count` of the page's `image-delivery-insight` finding on mobile (desktop's
when mobile has none; 3 when it is null), largest `filesize` first. At most 40 items in a plan, taking pages in the
packet's order. What is left over goes under "needs a person": "not known to be flagged" for a page's extra images,
"for the next job" past 40.

**One file, many places.** The same media item in several elements or pages is one upload and one item per element.

## What the copy must be

- **Width:** the file's own. Never send `max_width`.
- **A JPEG:** no `quality`. **A PNG:** `quality: 90`. Say in a PNG's item "PNG: look closely at edges and text".
- **Sizes.** A background and an overlay serve the file itself, so any copy will do. An image widget serves the size
  its `image_size` setting names:

  | `image_size` | The new media item must have |
  |---|---|
  | `full` | Nothing more |
  | `thumbnail`, `medium`, `medium_large`, `large` | That size, in its `media_details.sizes` |
  | Missing | Every size the old item has |
  | Anything else (`custom`, a theme's size) | Not an item: "needs a person" |

  A copy that lacks a size the element needs: the item is `skipped`, and the copy is named in the report.
