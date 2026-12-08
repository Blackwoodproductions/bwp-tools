# A PageSpeed fixes job's plan: items and what goes to a person

Read this, and `elementor-images.md`, before you write the `plan` stage.

## What the packet gives

- `approved.audit.pages`: the pages the job is about, worst first. Each has an address and, per device, a `score` and
  `findings`, each with `id`, `title`, `savings`, `item_count` (may be null) and `failed_checks`.
- `approved.audit.site_findings`: each finding with the number of pages it is on.
- `context.system_articles`: the audit's pages that are CADE articles.
- `context.named`: the pages the person named at the start.

A finding says what is wrong and how many, never which images. You find the images by reading the page.

## Page by page

Take the pages in the packet's order. For each:

1. **Is it CADE's?** A page in `context.system_articles`, a page under the FAQ address (SKILL.md, "Content CADE
   published"), or a post whose `meta.cadeID` is filled: no item. One "needs a person" entry, "CADE published this
   page; it is not changed from here".
2. **Does it have `image-delivery-insight`** among its findings, on either device? If not, no item for it.
3. **Find the document.** The lookup in SKILL.md, "Content CADE published", gives the post id, which is the Elementor
   document id. An address it does not find is "needs a person": "a plugin's own page".
4. **Read the outline, then the settings** of every `image` widget and every container, section and column, 20 ids a
   call.
5. **Read the media items** those settings name, ten at a time.
6. **Apply `elementor-images.md`:** "Where an image sits" and "Which images become items".

## An item

```
{
  "id": "p43438-26bc252",
  "finding_id": "image-delivery-insight",
  "page_url": "https://example.com/locations/berlin/",
  "summary": "The main image on the Berlin page is a 307 KB JPEG. A WebP copy is smaller and looks the same. This image is my pick from the page, not Google's: the finding gives a count.",
  "field": "Elementor page 43438, image 26bc252: image",
  "current": "media 43495: https://example.com/wp-content/uploads/2026/06/berlin1-1.jpg, JPEG, 307 KB, 750×563",
  "proposed": "A WebP copy of it, in its place"
}
```

- **`id`:** at most 32 characters. `p{page id}-{element id}`, with `-bg` or `-ov` added for a background or an
  overlay.
- **`page_url`:** the page's address exactly as the packet gives it. CADE refuses any other.
- **`field`:** `Elementor page {id}, image {element id}: image`, or `… container {element id}: background_image`, or
  `… container {element id}: background_overlay_image`. Use the element's own `type` for the middle word.
- **`current`:** begins `media {id}:`. **A later session puts the image back from this**, so the media id is first
  and the address is whole.
- **`summary`:** 300 characters at most. Say the image is your pick. For a background or an overlay, add "Text often
  sits on it: look at the page afterwards." For a PNG, add "PNG: look closely at edges and text."
- This version writes no item without a `page_url`.

## What goes to a person

Each entry is `{finding_id, page_url, reason, instruction}`. `finding_id` is never empty. For a reason that is about
the whole site (the login, the plugin, a network site), write **one entry only**: `finding_id`
`image-delivery-insight`, `page_url` `null`, and none of the per-page entries below.

| What you found | `reason` | `instruction` |
|---|---|---|
| An image in the page's content (a page not built with Elementor) | Content images come in a later version | Convert it with an image plugin, or replace it in the editor |
| An image in a place this version does not change | Name the element and its kind | Replace it in Elementor: open the page, pick the element, choose a WebP copy |
| An image in a header or footer template | Templates come in a later version | The same, in the template |
| A file edited in WordPress since it was placed | The page uses an older version of the file | Pick the image again in Elementor |
| A page's images beyond its `item_count` | Not known to be flagged | Nothing, unless the next test still flags the page |
| Items past 40 | For the next job | Start another job after this one |
| The login check failed | See SKILL.md | Its instruction |

**Every other finding** on a page goes to a person too, one entry per finding and page, with the "where the work is
done" text from `findings.md`. Do not write one entry per finding per device: one per finding per page.

## Before you submit

- Every item's `page_url` is one of the packet's pages, and `image-delivery-insight` is among that page's findings.
- No item is on a page of step 1.
- No two items name the same page, element and setting.
- At most 40 items.
