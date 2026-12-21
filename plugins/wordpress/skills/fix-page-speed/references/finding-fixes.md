# A PageSpeed fixes job's plan: items and what goes to a person

Read this, and `page-images.md`, before you write the `plan` stage.

## What the packet gives

- `approved.audit.pages`: the pages the job is about, worst first. Each has an address and, per device, a `score` and
  `findings`, each with `id`, `title`, `savings`, `item_count` (may be null) and `failed_checks`.
- `approved.audit.pages[]`, exactly: `url`, and `mobile` and `desktop`, each either null (no result: no findings) or
  holding `findings[]`. `image-delivery-insight` also holds `images`, the files Google flagged (`page-images.md`).
- `approved.audit.site_findings`: every finding of the last test, each with `id`, `title` and `page_count`, the
  number of pages of the whole test it is on. It is not a list of site-wide findings.
- `context.system_articles`: the audit's pages that are CADE articles.
- `context.named`: the pages the person named at the start.

- `approved.audit.not_tested`: the named pages the test has no result for. An older CADE does not send it.

**The same page.** Two addresses are one page when they differ only by `http`/`https`, `www.`, the host's case, a
closing slash, or anything after a `#`. Tracking parameters (`utm_…`, `gclid`) are ignored; any other query string
must be the same, and the path's case counts. This is how CADE compares them, and it is the test wherever two addresses are compared: a named page against
the packet's pages, and two of the packet's pages against each other. **Always write the packet's spelling,** never
the person's and never one you built.

**A job this session did not start:** say in the chat which pages it is about (`context.named`, or the worst pages
when that is empty) before you plan.

**The pages this plan works.** With `context.named` empty or missing: every page of `approved.audit.pages`. The same
when the packet has `context.named_only` and it is false: the job was started, before naming pages narrowed a job,
to fix the worst pages and the named ones; say so in the chat. Otherwise (`named_only` true, or a CADE that sends
none): the pages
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
  `job_release(job_id)`, say the named pages were not tested, and that this job has to be skipped before a new one
  can start (in the dashboard, or by `job_skip` here only when the person asks for it). **Never skip it yourself.**
  When the packet has pages with a result, list their addresses, so the person can name the right one in the new
  job. Plan none of them in this job: CADE refuses an item on a page the job does not name.

`image-delivery-insight` names the files it flags (`images`); a test made before CADE kept them has none, and then no
image item is planned (`page-images.md`).

## Page by page

**A job this session did not start** (taken up by name at `plan`): make SKILL.md's undo check first ("Start", "A job
this session did not start"), and write no plan when it fails.

**Before the first page,** read the site's swaps once, `api_get("{wp}/seo-toolkit/image-swaps")`: an image already
swapped gets no item (`page-images.md`).

Take the pages this plan works, in the packet's order. For each:

1. **Is it CADE's?** A page in `context.system_articles`, a page under the FAQ address (SKILL.md, "Content CADE
   published"), or a post whose `meta.cadeID` is filled: no item. When `image-delivery-insight` is among the
   page's findings, one "needs a person" entry for its images: `finding_id` `image-delivery-insight`, reason "CADE
   published this page; it is not changed from here", instruction "Nothing from here: CADE's content is changed in
   CADE". Its other findings get their entries as "Every other finding" says.
2. **Does it have `image-delivery-insight`** among its findings, on either device? If not, no item for it.
3. **Can the page take a `page` swap?** The plugin sets one only on a post or page it finds by the address. Look the
   page up (SKILL.md, "Content CADE published": `{wp}/posts` then `{wp}/pages` by slug, `page_on_front` for the
   homepage) and keep its post id for the cache step. When neither lookup finds it (a blog index, an archive, a
   plugin's page), or the packet's address has a query string, or the page found has another path than the packet's address
   (a redirect's target): **`site` items only** for its images, no `page` item,
   and say so in the chat. A narrower copy uploaded for such a page would be refused at the swap and left unused.
4. **Apply `page-images.md`:** collect and resolve the flagged files, sort each image, and give it its `site` and
   `page` items, main images first.

Any theme or page builder works: the job never reads or edits a page's content or builder data.

## An item

`page-images.md`, "The item", gives its shape. In short: `id`, `finding_id` (`image-delivery-insight`), `page_url`
(the packet's spelling), `summary` (opening with its scope), `media_id`, `source_url`, `widths`, `scope`, `field`,
`current` and `proposed`. CADE refuses an image item without `media_id`, `source_url`, `widths` and `scope`.

- **Every item names a `page_url`,** a site-wide one too (the first page that flags the image). CADE answers an item
  without a page with a finding ("Name the page…") to fix before the plan passes.
- **An item's image is one the finding flags on the item's page.** CADE compares `source_url` with the page's
  `images` and refuses the item ("is not an image this finding flags on this page") when none is a file of that
  image. A file the test loaded through an earlier job's copy (`from-{media id}-…webp`) counts as that media item's.
  A refused image the page does load another way goes to a person; never name another page or another image to pass.
- **The person approves the scope.** Group the plan's items by page, and say plainly which are site-wide.

## What goes to a person

Each entry is `{finding_id, page_url, reason, instruction}`. `finding_id` is never empty. For a reason that is about
the whole site (the plugin, the WordPress version, a test with no flagged files), write **one entry for the images**: `finding_id`
`image-delivery-insight`, `page_url` `null`, in place of every per-page image entry below, except the entry of a page CADE
published (step 1), which stays. Entries for other findings stay. A finding on every page this plan works (below) is the other entry with a null `page_url`.

| What you found | `reason` | `instruction` |
|---|---|---|
| A flagged image from another site | An image from another site | Replace it with one from the site's media library |
| A flagged file of the theme or a plugin | A file of the theme or a plugin, not the media library | Ask the theme's or the plugin's author, or replace it with a media library image |
| A flagged file that is in the uploads folder but in no media item | Not in the media library | Add it to the media library and use that copy |
| A flagged image that is not a JPEG, PNG or WebP | A {type} file | Replace it with a JPEG or WebP in the media library |
| A flagged crop no copy can stand in for | A crop WordPress made that a copy cannot stand in for | Nothing from here |
| An image found only in a CSS file (any builder's or theme's stylesheet) | An image in a stylesheet | Replace it in the theme's or the builder's settings |
| A test with no flagged files (one entry for the site's images) | The test was made before CADE kept the flagged files | Start another job once a new test is allowed |
| Items past 40 | For the next job | Start another job after this one |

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

- Every item's `page_url` is one of the pages this plan works, in the packet's spelling, and `image-delivery-insight`
  is among that page's findings.
- No item is on a page of step 1.
- One `site` item per image at most, and one `page` item per image per page.
- Each item has `media_id`, `source_url`, `widths` and `scope`, and its `summary` opens with its scope.
- At most 40 items.
