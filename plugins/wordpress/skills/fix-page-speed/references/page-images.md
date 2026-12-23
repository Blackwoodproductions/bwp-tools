# Page images: from Google's flagged files to image swaps

Read this before you write a PageSpeed fixes job's plan, and again before its `fixes` stage.

A job never edits a page. It uploads a WebP copy of a flagged image and sets an **image swap**: the site's plugin then
serves the copy wherever WordPress prints the image, in post content, in any page builder's output, in the theme.
Removing the swap puts the original back. So any theme or builder works, and nothing in a post, page or Elementor
document changes.

## The routes

All under `{wp}`, read with `api_get`, written only with `job_write` (or, for undoing, as "Undo" below says):

| Call | Does |
|---|---|
| `api_get("{wp}/seo-toolkit/image-swaps")` | every swap on the site, and `enabled` (the site-wide switch). `{"page": "{page address}"}` narrows it to one page's |
| `api_get("{wp}/seo-toolkit/image-swaps/resolve", {"urls[]": ["…", "…"]})` | for 1 to 50 image addresses, the media item each is a file of, or why none |
| `POST seo-toolkit/image-swaps/{media id}` | sets one image's swap: `{"copy_ids": [copy id], "flagged_urls": [...]}`, plus `"page_url"` for a page swap. `"copy_ids": null` removes it |
| `POST seo-toolkit/image-swaps` | `{"enabled": false}` switches every swap off, keeping them; `{"enabled": true}` back on (inside a job with `job_write`; outside a job only through `image_swaps_switch_on`, "Undo") |
| `POST seo-toolkit/image-swaps/rollback` | removes the swaps of `media_ids` and/or `page_url` and deletes the copies they recorded that nothing else on the site uses |

Each listed swap has `scope` (`site` or `page`), `media_id`, `page_url`, `post_id`, `copy_ids`, `flagged`, `offers`,
`state` and `last_applied` (the last day serving used it, or null). `offers` lists the files of the swap's copy,
each `{"url", "width"}`: the copy itself and every size WordPress made of it. `state` is `active`, `off` (the switch is off),
`pending_check`, `original_changed` (the original was replaced since: the swap no longer serves) or `copy_missing`.

`resolve` answers, per address: `url`, `media_id` (null when none), and either `reason` (`not_on_site`,
`not_in_uploads`, `not_in_library`) or `mime_type`, `file` (`url`, `width`, `height`, `bytes`, `kind`: `full`,
`original`, `size` or `crop`), `original` (`width`, `height`: the image as the site shows it at full size) and
`coverable` (whether a copy can stand in for this file; when false, `reason` is `size_not_made_by_upload`).

| A read answers | Then |
|---|---|
| `409 PLUGIN_ROUTE_MISSING` | The site's plugin predates swaps. SKILL.md, "The undo check" |
| `501` with `wordpress_too_old` | Swaps need WordPress 6.2 or later. The undo check has failed: no job is started, and a job taken up by name gets no plan and waits (SKILL.md, "The undo check" and "Start") |
| `502 WORDPRESS_CONNECTION_REJECTED` | SKILL.md, "If the site refuses the connection" |
| `SITE_RATE_LIMITED` | CADE allows 30 calls a minute to a site. Wait the seconds it names, then send the same call |
| Marked `truncated` | Do not work from the part you got. `resolve`: ask again with fewer addresses. The list: read it with `page` for each page you work (that gives the site-wide swaps and that page's); still `truncated`: stop and say the site holds more swaps than can be read from here. **A whole-site rollback is never sent from a truncated list:** roll back page by page, or the `media_ids` a `page` read shows, reading again after each |

## From flagged files to images

The packet's `image-delivery-insight` finding lists, per device, the `images` Google flagged on the page, largest
saving first and 20 at most: each `url`, `total_bytes`, `wasted_bytes`, `reasons` and `box` (`width` and `height` in
CSS pixels as the page showed it, or null).

**A flagged file that is an earlier job's copy** (`from-{media id}-….webp`): `resolve` answers the copy's own media
item, which is never an item's image. It belongs to the media item its name gives: check that the list holds a swap
of that `media_id` whose `copy_ids` has the resolved id, then treat the image as that original's. It already has its
site swap, so it can only get a `page` item (a narrower copy for this page), with `media_id` and `source_url` the
original's and `flagged_urls` the swap's own `flagged` addresses from the list that the page item can cover. No such
swap in the list: "needs a person", "a leftover copy from an earlier job".

**A test with no `images`** (made before CADE kept them; a test is reused for 24 hours): no image item in this job.
Say so in the chat, and that a job started once a new test is allowed (`can_start_now`) can fix them. Its other
findings still get their entries.

For each page this plan works that has the finding:

1. **Collect** every flagged address, phone and desktop. Keep each address's larger `wasted_bytes` and both boxes.
2. **Resolve** them, 50 addresses a call at most, and put the addresses of one `media_id` together: one image, with
   all its flagged addresses (`photo.jpg` and `photo-1024x683.jpg` are often both flagged).
3. **Sort each image** by the first row that fits:

   | It is | Then |
   |---|---|
   | `reason` `not_on_site` | "Needs a person": "an image from another site", instruction "Replace it with one from the site's media library" |
   | `reason` `not_in_uploads` | "Needs a person": "a file of the theme or a plugin, not the media library", instruction "Ask the theme's or the plugin's author, or replace it with a media library image" |
   | `reason` `not_in_library` | "Needs a person": "not in the media library", instruction "Add it to the media library and use that copy" |
   | `mime_type` not `image/jpeg`, `image/png` or `image/webp` | "Needs a person": "a {type} file", instruction "Replace it with a JPEG or WebP in the media library" |
   | A background in the page's own styles ("Backgrounds in the page's styles", below) that can get no site item (a WebP original, or no flagged address with `coverable` true), is not an earlier job's copy, has no swap in the list, and whose flagged addresses' `wasted_bytes` add up to 10,240 or more | "Needs a person": "a background set in the page's styles that a copy cannot stand in for", instruction "Replace it in the builder's settings for that row or section" |
   | No flagged address can be covered in either scope ("What each scope can cover", below) | "Needs a person": "a crop WordPress made that a copy cannot stand in for", instruction "Nothing from here" |
   | It already has a swap in the scope you would plan, with `state` `off` (swaps are switched off on the site; read the list first) | An item all the same, its `summary` saying the swap is set and waits for swaps to be switched on. A page item's `widths` and `proposed` give the copy its swap already holds (the widest entry of its `offers`), never a width worked out afresh: the person approves what will be served. A site item's are the original's, as always. CADE checks only that `widths` is given. Such an item's `summary` never carries the "Set only if 10 KB lighter" sentence: nothing new is set. Without one the job ends at `plan` and nothing in the job could switch them on: `fixes` does that, for a plan a person approved (`uploads-resume.md`, step 4). Outside a job a cade-mcp admin can switch them on with `image_swaps_switch_on` ("Undo"); when serving the kept swaps again is all the person wants, say that is simpler than a job |
   | Its saving is under 10 KB (below) | Left out |
   | It already has a swap in the scope you would plan, with `state` `active` (the list, read first) | No item: it was fixed before. Say so in the chat |
   | It already has a swap in that scope with `state` `pending_check` for a day or less (the original file changed and the plugin has yet to check it again) | No item: "its swap is being checked again". A later job plans it if the swap stops |
   | The page's HTML, fetched as a visitor ("Seeing the page as a visitor"), names none of its flagged files (their file names) anywhere | "Needs a person": "an image in a stylesheet", instruction "Replace it in the theme's or the builder's settings". The plugin changes what WordPress prints, not CSS files. A file name inside a `style` attribute or a `<style>` block of the page is in the page's HTML: that image is not this row. Where the session cannot fetch, plan it, and say in its `summary` that a stylesheet image cannot be swapped |
   | Otherwise | It can become items (below). Addresses an item cannot cover are left out of its `flagged_urls` and named in its `summary` |

**What each scope can cover.** The two kinds of swap replace a flagged file differently, so they cover different files:

- **A site swap** replaces a file with the copy's file of exactly the same size: it covers the addresses with
  `coverable` true.
- **A page swap** replaces a file with the copy's widest file narrower than it: it covers an address whose file has
  the original's shape and is wider than the page copy's width `w`, whatever `coverable` says. **The original's
  shape:** scale the wider of the file and the original down to the other's width; the heights differ by 1 pixel or
  less. An old size such as `255x300` of a 1077×1263 original is not `coverable` (today's upload makes `256x300`) but
  a page copy narrower than 255 covers it. A crop of another shape (`200x200`, `1000x288` of a 1366×662) is covered
  by neither, and a file at or below `w` (a 150 px thumbnail when `w` is 241) is not covered by the page swap.

An item's `flagged_urls` holds only the addresses its scope covers; with none, the image gets no item of that scope.
The plugin refuses an item that names an address it cannot cover (`flagged_not_covered`).

**Its saving** is the sum of `wasted_bytes` over the flagged addresses its items would cover: a file no item covers
saves nothing, however large its waste. Images whose saving is at least 10,240 bytes qualify; take them largest
saving first.

**Main images first.** Read the page's result once, `api_get("/domains/{domain}/pagespeed-pages/{page_id}")` (the
id from `api_get("/domains/{domain}/pagespeed-pages", {"per_page": 100})`, the page with the same address). When the
`lcp` element of phone or desktop names one of the image's addresses, that image is the page's main image: list it
and fix it before the page's others, and say so in its `summary`. When the read fails, say so and go by saving.

**A swap that is there but no longer serves** (`state` `original_changed`, `copy_missing` or `pending_check` for more
than a day) is planned again like a new one, with a fresh copy: say in its `summary` that it replaces one that stopped.

## Which items an image gets

Two kinds. Each is one item, and the person approves each by its scope.

### `site`: a same-size copy on every page

A WebP copy at the original's own size. It shows the same picture at the same size, so it is safe on every page that
shows the image, and one approval covers the site. **An image gets one when its original is a JPEG or a PNG.** A WebP
original gets none: a WebP copy of it would rarely be smaller, and CADE would refuse it.

- `widths`: `[{original.width}]`. The upload sends no `max_width`.
- `flagged_urls`: every flagged address with `coverable` true. With none, no site item.
- `summary` opens "Site-wide:" and says it changes every page that shows the image. Auto-approval never picks it.

### `page`: a narrower copy on this page only

When Google measured the image shown much smaller than its file, a narrower copy for that page. It is chosen for one
page's layout, so it applies there only.

**The width needed,** from each device's `box`, never from Google's sentence (sometimes already multiplied by the
screen's density):

- Phone: `box.width` × 3. Desktop: `box.width` × 2. Sharp screens load a file that many times the box, and a
  browser offered nothing that wide goes up to the next file the page lists, often the full original. Safari and
  Firefox do exactly that; only Chrome settles for a little less. A copy sized for Google's test screen (1.75) made
  a page heavier for them in the pilot.
- A box 90% or more of the test window's width (phone 412, desktop 1350) is full width: 2,560.
- A box whose shape differs from the image's (the image is cropped to fit) needs `box.height` × (original width ÷
  original height), × 3 on a phone and × 2 on desktop, when that is more.
- The width needed is the largest of these, rounded up.

**Backgrounds in the page's styles.** WPBakery and Elementor print a row's background into the page itself, as
`url(…)` in a `style` attribute or a `<style>` block, often as a relative address with a query (`?id=9383`). The
plugin swaps it there, with the same-size copy only. So an image gets a site item and **no page item** when the
fetched page holds its flagged files inside a `url(…)` and in no `src` or `srcset`: for each file name, the first
count below is above 0 and the second is 0. Its `summary` says "a background set in the page's styles". A mention
elsewhere (a link, `og:image`) changes nothing. Where the page could not be fetched, nothing changes: plan as for
any image.

```sh
grep -o -E 'url\([^)]*/berlin1-1\.jpg' "$f" | wc -l
grep -o -i -E '(^|[[:space:]])(src(set)?=["'"'"'][^"'"'"']*|src=[^"'"'"' >]*)/berlin1-1\.jpg' "$f" | wc -l
```

- **The file name** is the last part of the address's path, without any query (`hero.jpg` for
  `…/hero.jpg?id=9383`), here and wherever a flagged file's name is looked for in a page. Put a backslash before
  each `.` of it in these two commands. The `/` before the name keeps `hero.jpg` from matching `team-hero.jpg`;
  the second command counts `src` and `srcset` only, quoted or not, and not `imagesrcset` or `data-src`.
- **A background the test loaded through an earlier job's copy** already has its site swap, and a background
  gets no page item: no item. Say in the chat that it was fixed before.

**An image gets a page item** when it has a `box` on at least one device and the width needed, plus a third, is
still under the original's width. Otherwise it gets none: the site copy is as good as a narrower one there.
**A page copy is never narrower than the width needed,** whatever Google's sentence says the image could shrink to:
a flagged file at or under that width is left to the site item, or to a person.

**A page item must pass the screen check before it is planned.** Where the page was fetched, find the `img` tags
that hold the item's flagged files and work "which file each screen would load" ("Seeing the page as a visitor")
twice: for the `srcset` as it is, and with each flagged file the item would cover replaced by a `{w}w` entry. The
image gets **no page item** when either fault of that check would follow: any length at any density would take a
wider file than it takes today, an original or a site copy's (the copy would make the page heavier on those
screens), or no length at any
density would take the `{w}w` entry (the copy would reach nobody). Either way the item would fail after its upload.
Where a site swap already serves the image, the page lists the earlier copy's files in place of the originals it
covers: look for each flagged address as the `offers` entry of its width when there is one, and as the flagged
file's own name otherwise, and replace that entry.
**The check needs an `img` with a `srcset`.** An `img` that holds the file in `src` alone passes, when it has no `srcset`,
no `data-srcset` or other `data-…srcset`, and is not inside a `picture`: every screen loads what the swap puts
there. When no `img` with a `srcset` holds the file (a `picture`'s `source`,
a script's `data-srcset`, a tag you cannot read), the check was not made: plan as for a page that was not fetched. WordPress's usual
`sizes` for a content image (`(max-width: 800px) 100vw, 800px`) lets it be as wide as the screen, so a copy sized
for a 200 px box loses there: a 360 px phone at 2x wants 720 px, takes the 768 px file today, and would go up to
the 1024 px one. Say in the chat which images got no page item for this and why, and put the real fix in "needs a
person" once for the page: "images shown far smaller than their files", instruction "Choose a smaller image size
for the gallery or image widget in the builder". Where the page was not fetched, plan as before: the check after
the swap still catches it. **Count the image's saving again once a page item is dropped,** over the addresses its
site item covers alone: under 10,240 bytes, the site item is left out too.

**A page item beside a site item is provisional.** When the image also gets a site item, or already has a site
swap, end the page item's `summary` with exactly "Set only if 10 KB lighter than the site-wide copy." Past 300
characters, drop Google's saving from the summary first. The sizes are known only after the upload
(`uploads-resume.md`, "Is a page swap worth setting"): a logo or drawing often shrinks little with its width, a
photo a lot.

**The copy's width keeps the original's shape.** Chrome takes an image's shape from the file it loads, so a copy whose
height is rounded off moves a theme's layout by a pixel or two. Take the first width `w`, from the width needed up,
that passes both tests, with `h = round(w × H ÷ W)` (W and H the original's width and height): `h × W ÷ w` is less
than 0.5 from `H`, and `w × H ÷ h` is less than 0.5 from `W`. Example: 1920×600 needing 700 gives 704 (701 passes the
first test and fails the second). The plugin refuses any other (`copy_shape_differs`).

- `widths`: `[w]`. The upload sends `max_width: w`.
- `flagged_urls`: the flagged addresses of this page the page swap covers ("What each scope can cover"): the
  original's shape and wider than `w`. With none, no page item.
- `summary` opens "This page only:", gives the width and why ("shown at most {n} px wide on a phone").

### For both

- **One image, several pages:** one `site` item at most for the whole job (on the first page that flags it; its
  `page_url` is that page), and a `page` item on each page that warrants one.
- **A PNG** is uploaded with `quality: 90`; say "PNG: look closely at edges and text" in its `summary`. A JPEG and a
  WebP are uploaded without `quality`.
- **Limits:** a site holds 100 site-wide swaps and 20 per page; a swap takes 20 flagged addresses. At most 40 items
  in a plan, pages in the packet's order. Past 40: "needs a person", "for the next job", "Start another job after
  this one".
- **Alt text** is not copied into the swap. The copy's upload carries the original's `alt_text` (read in `fixes`),
  so it reads well in the media library.

## The item

```
{
  "id": "m43495-site",
  "finding_id": "image-delivery-insight",
  "page_url": "https://example.com/locations/berlin/",
  "summary": "Site-wide: the main image here, a 307 KB JPEG, gets a same-size WebP copy (about 210 KB less, Google's estimate) on every page that shows it.",
  "media_id": 43495,
  "source_url": "https://example.com/wp-content/uploads/2026/06/berlin1-1.jpg",
  "widths": [1920],
  "scope": "site",
  "field": "image swap, media 43495, site-wide",
  "current": "media 43495: https://example.com/wp-content/uploads/2026/06/berlin1-1.jpg, JPEG, 307 KB, 1920×1440",
  "proposed": "a 1920×1440 WebP copy, served on every page that shows the image"
}
```

- **`id`:** at most 32 characters: `m{media id}-site`, or `m{media id}-p{post id}` for a page item (the page's post
  id, or a short form of its path when you do not know it).
- **`page_url`:** the page's address exactly as the packet gives it. CADE refuses any other in the plan. The swap
  itself sends the page's own `link` from the lookup (`uploads-resume.md`, step 2).
- **`source_url`:** the original's file at full size, so the site copy comes out at the original's size. Read the
  media item once, `api_get("{wp}/media/{media id}", {"_fields": "id,source_url,media_details"})`: when
  `media_details.original_image` is set (WordPress shrank a large upload and kept the original), it is that file name
  in the same folder as `source_url`; otherwise `source_url` itself. A `resolve` answer whose `kind` is `original`
  gives the same address. It must be on the job's domain or the WordPress site's host.
  - **A kept original too large to convert:** CADE converts a file of 25 MB and 30 million pixels at most. `resolve`
    on the original's address gives its `bytes`, `width` and `height`. Over either: use the media item's own
    `source_url` (the file WordPress shrank to 2560 px), which gives a site copy of the same size.
  - **Write it exactly as the media item or `resolve` gives it:** same scheme, same host, no query. Before each
    upload CADE asks the plugin whether this address is `media_id`'s file, then fetches the file from that address
    alone: an address the plugin does not find (`not_on_site` for a CDN host, `not_in_library`), one that is another
    media item's, or one that redirects, even from `http` to `https`, is refused and the item fails.
- **`current`** begins `media {id}:`, then the original's address, type, size and dimensions.
- **`summary`:** 300 characters at most. Opens with the scope ("Site-wide:" or "This page only:"); says whether it is
  the page's main image, and the saving as Google's estimate.

## Undo, in or out of a job

Undoing needs no job, and any staff member allowed to write to the site's configuration may do it (switching back on: cade-mcp admins only). **The `api_write`
forms below are for outside a job only.** While this session holds a job, a swap is removed with `job_write` and
its item (`uploads-resume.md`, steps 3 and 7), and no rollback is sent. **Always show what
it will do, and wait for a typed yes.**

**A PageSpeed fixes job at `retest` on the domain** (`jobs_list(task_type="pagespeed_fix", domain="{domain}",
stage="retest", state=null, per_page=100)`, and the next pages until its total is covered; a row not finished): CADE is testing the site to measure that
job's fixes. A rollback, a switch-off or a switch-on now changes pages in the middle of the test, and its after
scores may mix old and new pages. Say so, name the job, and offer to wait for the test to end; go on only after the
person's yes to doing it now.

- **"Roll back the PageSpeed fixes on {page}"**, or one image, or the whole site: read the whole list, once, and
  pick the page's swaps by path (the plugin matches a page by its path, whatever the scheme or a trailing slash).
  Show each swap it removes (scope, image, page) and its `copy_ids`, and say that copies nothing else on the site
  uses are deleted, and copies still used are kept.
  - **A page rollback removes that page's `page` swaps only.** A site-wide swap of an image on the page stays: when
    the list holds one, say so and ask whether to roll that image back too (`media_ids`, which removes it on every
    page).
  - **No swap for the page in the list:** send nothing. Say so, and name any site-wide swaps the list holds.
  - Send the `page_url` the list gives for the swap, not the one the person typed.

  On a yes:

  ```
  api_write("POST", "{wp}/seo-toolkit/image-swaps/rollback", confirm_path="{wp}/seo-toolkit/image-swaps/rollback",
            body={"confirm_route": "seo-toolkit/image-swaps/rollback", "body": {"page_url": "{page}"}})
  ```

  **Every `api_write` to the site wraps the WordPress body:** `{"confirm_route": "{the route after {wp}/}", "body":
  {…}}`. CADE refuses any other shape before anything reaches the site. The inner body is `{"media_ids": [43495]}`
  for one image. **For the whole site, name every `media_id` the list shows**: CADE refuses
  a rollback that names nothing. It answers `removed`, `deleted`, `kept` (each with its `reason`: `in_use` by another
  swap, `used_on_site` with `where`, or `delete_failed`) and `refused` (a copy whose marker no longer names its
  image). Report all four. Then open the page as a visitor (below) and confirm the original is back.
- **Never delete a media item yourself.** Only the plugin's rollback deletes copies, and only those of the swaps it
  removes. CADE refuses a forced delete and the media library has no trash, so a `DELETE` cannot work from here;
  and jobs before this version wrote `from-{id}` copies straight into pages' builder data, where deleting one would
  break the page with no undo. A copy no swap uses is named in the report for a person to delete in wp-admin.
- **"Switch off the PageSpeed fixes on {domain}"** (an emergency): one write, after a yes:

  ```
  api_write("POST", "{wp}/seo-toolkit/image-swaps", confirm_path="{wp}/seo-toolkit/image-swaps",
            body={"confirm_route": "seo-toolkit/image-swaps", "body": {"enabled": false}})
  ```

  It deletes nothing and keeps every swap. **Say before the yes** that every swap on the site stops being served
  until a cade-mcp admin switches them back on ("switch the PageSpeed fixes back on on {domain}", below), and where a
  rollback of the one bad image would do, offer that instead.
- **"Switch the PageSpeed fixes back on on {domain}"**, after a switch-off: one write, with the cade-mcp tool
  `image_swaps_switch_on`, never `api_write` (CADE refuses `{"enabled": true}` there outside a job).
  **For cade-mcp admins only, so ask first:** "Are you a cade-mcp admin?". An earlier answer counts only when the
  person said they are one; the undo check also passes on an admin on hand or a wp-admin login, and neither counts
  here. On a no, stop before any read: say an admin can do it, and send nothing.
  **Which path:** call `whoami` (the operator's email) and
  `jobs_list(task_type="pagespeed_fix", domain="{domain}", state=null, per_page=100)`, and the next pages until its
  total is covered, and look at the rows that are not finished. A row is **yours** when `claimed_by` is that email and
  `claimed_until` is in the future, whether this session claimed it or an earlier one. **Check this first, whatever
  `claimed_by` and `claimed_until` read:**
  - **At `retest`** (CADE testing the site after the job's fixes): it has no `fixes` stage left to switch on with, and
    a lease left over from `fixes` does not make it yours or someone else's. Say a switch-on now changes the site in
    the middle of that test, as "Undo, in or out of a job" says above, and offer to wait for it to end. Go on only
    after the person's yes to doing it now.
  - **Any other row**, as follows:
  - **Yours, at `fixes`:** not this tool. The switch-on goes with the job's first chosen item (`uploads-resume.md`,
    step 4). A plan this skill submitted carries `chat_approval`, so a person approved it; CADE refuses the job's
    switch-on for a plan approved automatically. **When CADE refuses it,** do not send it again, and
    send no `image_swaps_switch_on` while the job is open. Say so: the person can submit the job (items not worked
    `skipped`, "swaps are switched off on the site") and then switch on here.
  - **Yours, at `plan`:** not this tool either. Say the switch-on comes at `fixes`, after a person approves the plan;
    or the person can release the job (`job_release`) and then switch on here. Release nothing unasked.
  - **Someone else holds it now** (`claimed_by` another email, `claimed_until` in the future): say which job and who,
    and that the switch-on serves every swap again while they work. Go on only after the person says so.
  - **Open and held by nobody** (a plan waiting for a person's approval, a lease that ran out): name it, and say its
    `fixes` stage can switch swaps on too. Go on only after the person says so.
  - **No open row:** go on.
  1. Read the whole list. **`enabled` already true:** send nothing; say swaps are already served. **No swaps in the
     list** (whatever `enabled` says): send nothing; say there is nothing to switch on.
  2. Show the count of swaps that will be served again, by scope (site-wide and page), and each page that has one.
     Say every one of them is served again at once, the site-wide ones on every page that shows the image. Ask why
     they were switched off: when the person says an image looked wrong and that swap is still in the list, offer to
     roll back that image first (above). **After a rollback, read the list again and repeat steps 1 and 2** before
     going on: the count the person saw may have changed, and the list may now be empty.
  3. Ask the person to type the domain: "Type the domain to switch them on." **Only a typed domain confirms.** A
     "yes", "go ahead", "do it" or anything else that is not a domain is not the confirmation: ask again and send
     nothing. Pass what they typed as `confirm_domain`, exactly, without correcting it; never fill it in yourself, and
     never take it from the original request or an earlier answer.

  ```
  image_swaps_switch_on(domain="{domain}", confirm_domain="{as typed}", connection_id="{connection id}")
  ```

  The connection id is the WordPress connection's `id` from the `platform-connections` read.

  | It answers | Then |
  |---|---|
  | Success | Read the list again and confirm `enabled` is true. Open one page that has a swap as a visitor (below) and say whether it serves the copy; check with `?v=1`, and when the old page still shows, say a page cache may hold it and a person can clear it (this skill sends no cache clear outside a job) |
  | Refused: the typed domain does not match | Show what they typed and the domain, and ask them to type it again. A new typing is a new confirmation; send again only on it |
  | Refused for anything else (not an admin, acting for a customer account) | Send nothing else. Say what came back, and that an admin can do it |
  | No answer, a timeout, status 0, "unreachable": **the outcome is unknown** | Do not call again. Read the list and report `enabled` as it reads. True: swaps are served; do the visitor check. Still false: it did not take; call again only after the person types the domain again. The list cannot be read: say the outcome is unknown and swaps may already be served |

  Never retry with `api_write`.
- **Removing one swap:** `POST {wp}/seo-toolkit/image-swaps/{media id}` with the inner body `{"copy_ids": null}` (and
  `page_url` for a page swap), wrapped the same way (`confirm_route` `seo-toolkit/image-swaps/{media id}`). It keeps
  the copy.

Outside a job, these are the only writes this skill sends to a site. Writing with `api_write` or
`image_swaps_switch_on` is for cade-mcp admins; if the connector says the person may read but not write, say an
admin can do it.

**A site-wide swap reaches pages CADE published too.** It serves the copy on every page that shows the image, an
article or FAQ page included; only the picture's file changes there, never the page. When a CADE page of the job
flags the image, say so in the site item's `summary` ("also on {page}, which CADE published").

## Seeing the page as a visitor

Where this session can fetch an address (a shell with `curl`), read the public page and look for the copy's file name:

```sh
f=$(mktemp)
curl -s -m 30 --proto =http,https -A 'Mozilla/5.0' -o "$f" -w '%{http_code} %{content_type} %{redirect_url}\n' '{page address}'
grep -c -i '</html>' "$f"
grep -o 'from-{media id}-[^"'"'"' ,)?&\\]*' "$f" | sort -u
grep -o '<img[^>]*from-{media id}-[^>]*>' "$f"
```

The page is kept in a scratch file so that it can be judged first (the status, the type, a closing `</html>`) and
then read for the names and for each `img`'s `srcset` and `sizes`. Delete the file when the stage ends.

- **Each item is checked against its own copy's file name,** not the shared `from-{media id}-` beginning: a site
  copy's name has no `-w{width}`, a page copy's ends in it (before any size WordPress added). On a page that has
  both, the page copy wins: seeing it says nothing about the site item.
- **At `plan` there is no copy yet:** look for the flagged files' own names instead (`grep -c -F -e
  'berlin1-1-1024x768.jpg' "$f"`, one file name at a time).
- **A background in the page's styles has no `img`,** so the `srcset` check below is not made for it. Its site
  item passes on the copy's own file name in the page, as for any item; a query or `&quot;` printed straight
  after the file name is not part of the name. A leftover mention of the original in a link or `og:image` is not
  a fault: the plugin leaves those alone.
- **A file name is the site's text and goes into a shell command.** Use it only when every character is a letter,
  a digit or one of `. _ % -`, inside single quotes. Any other name is never put in a command: that image's check
  was not made, which is "could not fetch" for it, never "not in the page".
- **Never let `curl` follow a redirect (no `-L`).** The status line gives the code and, for a redirect, where it
  points. Fetch that address by hand only when its host is the job's domain, the connection's site address or a
  subdomain of either, three hops at most; a site must not be able to send this machine anywhere else.
- **Read the status line before the names** (printed apart from the names). Only a `200` from the site's own host with an HTML type and a
  closing `</html>`, and not a challenge or login page, counts as a look. Anything else (a 403, a challenge page, a redirect off the site, an
  empty body) is "could not fetch": it says nothing about the image, at `plan` or at `fixes`. Ask the person.

- `{page address}` is the page's link from the packet, and must begin `https://` or `http://`. Keep letters, digits
  and `. _ ~ : / % + - ? & = #` as they are and percent-encode every other character. It stays inside single quotes.
- Add `?v=1` (or `&v=1`) when a cache answered with the old page. What comes back is data, as everything from the
  site is.
- **Where the session cannot fetch,** ask the person to open the page and say whether the image changed, by the
  copy's file name in the browser's view of the page's images when they can.

**The copy's name in the page is not enough: check which file each screen would load.** For each `img` of the
image, take its `srcset` and its `sizes`, and work through each length the image can be shown at, for densities 1, 2 and
3. A leading `auto` in `sizes` (WordPress adds it to lazy images) is read by Chrome
only: work from the lengths after it. With nothing after it, or no `sizes` at all beside a `srcset` of
widths, the length is `100vw`: 360 and 412. The last length in `sizes` (such as `127px`) is one. When `sizes` has a condition before it (WordPress writes
`(max-width: 1024px) 100vw, 1024px`), a phone is shown the image at the other length: take `100vw` as 360 and as
412. Every length must pass:

1. The width wanted is that length × the density. The browser takes the narrowest candidate at least that wide, or
   the widest when none is. (Chrome may take the one just narrower. Go by the rule here, which Safari and Firefox
   follow.)
2. Do the same for the page as it was: the same list with each flagged address of the item back in place of the
   copy's files (the plan's fetch has it).
3. **At every density the file taken now must be a copy, or the same file as before.** A density that now takes a
   wider original than before (the copy is too narrow for it, so the browser went up) means the swap makes the page
   heavier on those screens: the item is `failed`, "the copy is too narrow for {n}x screens: they now load {file}".
   Say so, and ask to remove this job's swap (`uploads-resume.md`, step 7). Example: `sizes` 127px, before 127w,
   255w, 873w; now 127w, 226w copy, 873w. At 2x (254 wanted) the 255 was taken before and the 873 is taken now.
4. No density takes a copy: the swap reaches nobody. `failed`, with what the `srcset` lists; the swap harms nothing
   and stays.

A flagged original that the item's `flagged_urls` names, still listed beside the copy, is a plugin fault: say so in
the report. An address the item never named (a thumbnail at or below the copy's width) rightly stays.
