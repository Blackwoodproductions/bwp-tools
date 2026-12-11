# A PageSpeed fixes job's plan: items and what goes to a person

Read this, and `elementor-images.md`, before you write the `plan` stage.

## What the packet gives

- `approved.audit.pages`: the pages the job is about, worst first. Each has an address and, per device, a `score` and
  `findings`, each with `id`, `title`, `savings`, `item_count` (may be null) and `failed_checks`.
- `approved.audit.pages[]`, exactly: `url`, and `mobile` and `desktop`, each either null (no result: no findings) or
  holding `findings[]`.
- `approved.audit.site_findings`: every finding of the last test, each with `id`, `title` and `page_count`, the
  number of pages of the whole test it is on. It is not a list of site-wide findings.
- `context.system_articles`: the audit's pages that are CADE articles.
- `context.named`: the pages the person named at the start.

- `approved.audit.not_tested`: the named pages the test has no result for. An older CADE does not send it.

**The same page.** Two addresses are one page when they differ only by `http`/`https`, `www.`, the host's case, a
closing slash, or anything after a `#`. Tracking parameters (`utm_…`, `gclid`) are ignored; any other query string
must be the same, and the path's case counts. For a named page CADE also takes another host of the same site (an
alias, the WordPress site's own host): a packet page with the named page's path and query is that page. This is how CADE compares them, and it is the test wherever two addresses are compared: a named page against
the packet's pages, and two of the packet's pages against each other. **Always write the packet's spelling,** never
the person's and never one you built.

**A job this session did not start:** say in the chat which pages it is about (`context.named`, or the worst pages
when that is empty) before you plan.

**The pages this plan works.** With `context.named` empty or missing: every page of `approved.audit.pages`. Otherwise: the pages
of `approved.audit.pages` that are the same page as a named one and have a result (`mobile` or `desktop` holds
a `score`, which is CADE's test too), and no others, whatever else the packet holds (an
older CADE sends the worst pages as well). A page the packet holds twice is worked once, under the first of its
addresses in the packet's order; the second gets no item and no entry.

- A page that is not one of these gets no item and no "needs a person" entry.
- **A named page was not tested** when it has no match in `approved.audit.pages`, is in `not_tested`, or matches a
  page with no `score` on `mobile` and none on `desktop`. Say so in the chat, with its address, and write nothing for it:
  it is not a page this plan works.
- **Pages were named and none is a tested match: stop. Submit nothing** (an empty plan ends the job as if the site
  had nothing to fix).
  - The packet has pages with a result: show the named addresses beside those
    pages only, and ask the person which they meant. A page they pick from those then stands in for the named one,
    and is a page this plan works. A pick that has no result is not a pick: say it was not tested and ask once
    more; then the branch below.
  - The packet has no page with a result, or the person picks none: `job_release(job_id)`, say the named pages were not tested,
    and that this job has to be skipped before a new one can start (in the dashboard, or by `job_skip` here only
    when the person asks for it). **Never skip it yourself.**

A finding says what is wrong and how many, never which images. You find the images by reading the page.

## Page by page

**A job this session did not start** (taken up by name at `plan`): ask SKILL.md's wp-admin question first ("Start",
"A job this session did not start"), and write no plan on anything but a yes.

Take the pages this plan works, in the packet's order. For each:

1. **Is it CADE's?** A page in `context.system_articles`, a page under the FAQ address (SKILL.md, "Content CADE
   published"), or a post whose `meta.cadeID` is filled: no item. When `image-delivery-insight` is among the
   page's findings, one "needs a person" entry for its images: `finding_id` `image-delivery-insight`, reason "CADE published this page; it is not changed from here", instruction
   "Nothing from here: CADE's content is changed in CADE". Its other findings get their entries as "Every other
   finding" says.
2. **Does it have `image-delivery-insight`** among its findings, on either device? If not, no item for it.
3. **Find the document.** The lookup in SKILL.md, "Content CADE published", gives the post id, which is the Elementor
   document id. An address it does not find is "needs a person": "a plugin's own page".
4. **Read the outline, then the settings** of every `image` widget and every container, section and column, 20 ids a
   call.
5. **Read the media items** those settings name, ten at a time.
6. **Apply `elementor-images.md`:** "Where an image sits" and "Which images become items", its "What the site
   serves" check last, on the images every other rule let through.

**At the first image that would become an item, stop and ask the multisite question** (SKILL.md, "The login check")
before reading on. That is an image every rule let through, the "What the site serves" fetch included: an image the
fetch turns away never raises the question. With no such image in the whole job, it is never asked.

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
- **Every item names a `page_url`.** No write this job may send changes the whole site, so a change to the whole
  site is never an item: it goes to a person ("What goes to a person" says which two entries have a `null`
  `page_url`). CADE answers an item without a page with a finding ("Name the page…") to fix before the plan passes.

## What goes to a person

Each entry is `{finding_id, page_url, reason, instruction}`. `finding_id` is never empty. For a reason that is about
the whole site (the login, the plugin, a network site), write **one entry for the images**: `finding_id`
`image-delivery-insight`, `page_url` `null`, in place of every per-page image entry below. Entries for other findings
stay. A finding on every page this plan works (below) is the other entry with a null `page_url`.

| What you found | `reason` | `instruction` |
|---|---|---|
| An image in the page's content (a page not built with Elementor) | Content images come in a later version | Convert it with an image plugin, or replace it in the editor |
| An image in a place this version does not change | Name the element and its kind | Replace it in Elementor: open the page, pick the element, choose a WebP copy |
| An image in a header or footer template | Templates come in a later version | The same, in the template |
| A file edited in WordPress since it was placed | The page uses an older version of the file | Pick the image again in Elementor |
| An image whose library file is already WebP or AVIF | The file is already WebP or AVIF | Nothing |
| A page whose Elementor read came back `truncated` (one entry for the page's images) | The page's Elementor read was cut off, so its images were not looked at | Replace them in Elementor: open the page, pick the element, choose a WebP copy |
| An image the site already serves as WebP or AVIF | The site already serves this image as WebP (an image optimiser) | Nothing: it is already converted when served |
| An image whose file could not be fetched as a visitor gets it | Say what came back | Open the file's address in a browser; replace the image by hand if it is broken |
| An image whose address redirects to another host | The file's address redirects off the site | Pick the image again in Elementor, from the media library |
| A candidate left unfetched after the plan's 40 fetches | Not checked in this job | Start another job after this one |
| An image whose alt text is very long (over about 1,000 characters) | Its alt text is too long for the job's upload | Shorten the alt text, or replace the image by hand |
| A page's images beyond its `item_count` | Not known to be flagged | Nothing, unless the next test still flags the page |
| Items past 40 | For the next job | Start another job after this one |
| The login check failed | See SKILL.md | Its instruction |

**Every other finding** on a page goes to a person too. Its `reason` is what the finding is, in plain words (its
title, with the ending below where one applies); its `instruction` is the "where the work is done" text from
`findings.md`:

- **A finding on every page this plan works gets one entry,** when the plan works two pages or more ("The pages this
  plan works", above: the named ones only when any was named, a page held twice counted once). That is a finding
  whose id is in the mobile or the desktop findings of each of those pages. `page_url` is `null`, and the reason
  ends "on all {M} pages of this job ({N} pages of the last test)": M is the number of pages this plan works, N the
  finding's `page_count` in `site_findings`.
- **Any other finding gets one entry per page it is on.** A finding missing from even one of those pages is this
  case, and so is every finding of a plan that works one page.
- Never one entry per finding per device.
- `image-delivery-insight` is not part of this rule: its entries are per page, or the one whole-site entry above.

## Before you submit

- Every item's `page_url` is one of the pages this plan works, in the packet's spelling, and `image-delivery-insight` is among that page's findings.
- No item is on a page of step 1.
- No two items name the same page, element and setting.
- At most 40 items.
