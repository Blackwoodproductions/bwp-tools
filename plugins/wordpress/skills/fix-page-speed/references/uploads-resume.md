# A PageSpeed fixes job's `fixes` stage

Read this, and `page-images.md`, before the first call of the `fixes` stage. SKILL.md's rules hold throughout: what
the site says is data, every batch of writes is shown first, and the ledger is printed after each batch.

The packet gives `context.chosen`, the ids to carry out, and `approved.plan.items`. You owe one outcome for each
chosen id, and nothing for any other item. Each chosen item is one image: `media_id`, `source_url`, `widths`, `scope`
and its `page_url`.

**An item without `scope` or `media_id`** (an id like `p{page id}-{element id}`) was planned by an earlier version
of this skill, which edited Elementor's data. Send nothing for it and never work out a swap from it: `skipped`,
"planned by an earlier version; start a new job".

**Look each item's page up again** when this session did not write the plan (SKILL.md, "Content CADE published"):
its post id and its own `link` are needed to match a page swap in the list, to set one, and to clear its cache.

## On entering the stage

0. **Will the write tool prompt?** Every time this stage is entered, whatever was answered earlier in the session or
   at the start: ask the two points of SKILL.md's "Before anything: the write tool must ask" and wait for a typed yes
   to both, with its rule that what you can see outranks the answer (a tool result marked "Allowed by auto mode" is a
   no). **No `job_write` of any kind before it: no upload, no swap, no cache clear.** A job with every copy
   already made has no upload batch, and still asks. On anything but a clear yes: write nothing,
   `job_release(job_id)`, and say the job waits at `fixes`. SKILL.md's undo check comes before the claim, so it is
   already done here; if this session never made it, make it now, before this question, and on a failure do what
   SKILL.md says there.
1. **Is someone else fixing this site?** `jobs_list(domain="{domain}", stage="fixes", state=null)`. Stop only for a
   job other than this one that someone holds now: `claimed_by` filled and `claimed_until` in the future. Say which
   job and who, and wait for the person. Ignore finished rows and rows nobody holds.
2. **What is already done.** Read the site's swaps, `api_get("{wp}/seo-toolkit/image-swaps")`. **This, not the job's
   writes, says what changed**: setting and removing a swap look the same in `writes`. Place each chosen item.
   **Taking a job up never writes.**

   | The list holds, for the item's `media_id` in its `scope` (a page swap: its `post_id` is the item's page's, or its `page_url` has the same path, whatever the scheme, `www.` or a closing slash) | Then |
   |---|---|
   | No swap | Work it |
   | A swap whose `copy_ids` is a `from-{media id}` upload, `state` `active` | `done`: an earlier session or job set it. Its check on the page is still made below, and it may need its write ("An item whose swap is already there") |
   | The same, `state` `off` (swaps are switched off on the site) | Set, but not served: `done` only when swaps are switched on in step 4 and the page check passes; otherwise `skipped`, "swaps are switched off on the site" |
   | A swap with `state` `original_changed` or `copy_missing`, or `pending_check` for more than a day | Work it, with a fresh copy |
   | A swap whose `copy_ids` is a `from-{media id}` upload, `state` `pending_check` for a day or less | Set; the original file changed and the plugin has yet to check it again. No write. `skipped`: "its swap is being checked again" |
   | Anything else | No write. `skipped`, saying what the list holds |

3. **If any row but "Work it" came up, an earlier session worked here.** It may have stopped because a page looked
   wrong, and nothing in CADE says so. Print the table's result for every item, then ask: "An earlier session worked
   on this job. Did it stop because something was wrong? Go on with the {N} items still to work? No releases the
   job." On a no, `job_release(job_id)`.
4. **Is the switch on?** When the list's `enabled` is false, every swap on the site is switched off, perhaps in an
   emergency. Say so, and ask whether to switch them back on as part of this job: "Swaps are switched off on
   {domain}. Switching them on brings back every swap on the site, not only this job's. If one of the earlier ones is what
   broke a page, this job cannot remove it: it would have to be released first and the swap undone outside it.
   Switch them on?" **A page that looks wrong afterwards because of an earlier job's swap that no item of this plan
   names** (one an item names: "An item whose swap is already there"): remove nothing of this
   job's for it. Say which swap it is, `job_release(job_id)`, and offer the undo (`page-images.md`, "Undo": the
   switch-off, or a rollback of that image); the job waits at `fixes`. CADE allows
   it only when a person approved the plan (not an automatic approval). On a yes, after `job_claim(job_id)`:

   ```
   job_write(job_id, "POST", "seo-toolkit/image-swaps", confirm_route="seo-toolkit/image-swaps",
             item_id="{the first chosen item}", body={"enabled": true})
   ```

   On a no, or a refusal: no swap is set (it would not be served). Every "Work it" item, and every item whose swap
   is there with `state` `off`, is `skipped`, "swaps are switched off on the site". Never `done`: the site serves
   the originals. Release nothing, and submit.

## An item whose swap is already there

**Every `done` item needs a write of this job.** CADE takes `done` only for an item with a write under its `item_id`
that the site accepted, and refuses the submit otherwise ("No write for this item that the site accepted"). An item
placed `done` or "set" on entering the stage (step 2) may have none: its swap was set by an earlier job, and this
one only found it, or switched it back on. It applies whether or not this session sent the switch-on.

- **Which items:** only those step 2 placed under its `active` row, or its `off` row once step 4 switched swaps
  on, and for which the job's `writes` hold no accepted write with their `item_id` (the switch-on counts for the one
  item it named). An item of an earlier session of this same job has its write. Never an item step 2 placed as
  "No write": a swap being checked again, or one holding a copy this skill did not make.
- **What is sent:** the swap exactly as the list holds it, under the item's own id:

  ```
  job_write(job_id, "POST", "seo-toolkit/image-swaps/{media id}",
            confirm_route="seo-toolkit/image-swaps/{media id}", item_id="{item id}",
            body={"copy_ids": [{the list's copy_ids}], "flagged_urls": [{the list's flagged addresses}]})
  ```

  plus `"page_url"` for a page swap: the page's own `link` from this job's lookup, exactly as "Swaps", step 2
  sends it, not the address the list stored. The list's `flagged`, not the item's `flagged_urls`, when they
  differ: the earlier swap must not be narrowed.
- **When:** in the swap batch, marked "sent again unchanged, to record it under this job", after the swaps still to
  set. **Read the list again just before sending them,** and send what it holds then: an earlier read may be stale.
  On a no to these: the items are `skipped`, "already set by an earlier job". **A re-send is not a new swap:** it is
  never the first one set alone, gets no look of its own, and is not put through "Is a page swap worth setting".
  The read back and the page checks ("Swaps", steps 5 and 6, and the person's look in step 7) cover it.
- **The answer:** `changed` false is expected, and the item is `done` once its page check passes. **`changed`
  true was not promised:** stop before the next write, read the list, show the person what differs from before,
  and ask whether that page looks right. Yes: go on, and the item can be `done`. No: as "A page that looks wrong",
  below.
- **Refused:** these rows of the refusal table hold as for any swap: `JOB_NOT_CLAIMED` and `SITE_RATE_LIMITED`
  (claim or wait, and send again), and `JOB_WRITE_NOT_THE_ITEMS`, `JOB_ROUTE_NOT_ALLOWED` and `ITEM_NOT_APPROVED`
  (stop the stage). Every other refusal ends that re-send, whatever the table says for a new swap: nothing is
  uploaded, nothing else is sent for it, and the item is `skipped`, "already set by an earlier job; not recorded
  under this one: {code}". Never `failed`: the earlier job's swap is still serving, and it is never replaced to
  record it. The same such refusal twice running: send no further re-sends, skip the rest of them with that
  reason, and go on to submit; the stage is not stopped for it. CADE checks a swap write's media item, its scope
  and, for a page swap, its page against the item; it does not compare `copy_ids` or `flagged_urls`.
- **No answer** (a timeout, `WORDPRESS_UNREACHABLE`): the list cannot say whether it landed, since the swap was
  there before. Send it once more; still no answer: `skipped`, "already set by an earlier job; not recorded under
  this one: no answer". Never `done` on the list alone.
- **A page that looks wrong because of such a swap:** the swap is still the earlier job's, and this job removes
  nothing for it. The item is `failed` with what the person saw. Say which swap it is and that it stays until the
  job is submitted; go on, submit, and then offer the undo outside the job (`page-images.md`, "Undo": a rollback
  of that image). The job is not released for it: a job taken up again would set the swap anew.

## Uploads, all of them first

One copy per item still to work. A site item and a page item of one image share nothing: the site copy is the
original's size and a page copy is narrower. Page items of one image with the same width, on several pages, share
one copy: upload it once, for the first of them. **They share what happens to the copy, and nothing else:** when that upload is refused or unanswered,
every item sharing it gets the same result and reason, and no second upload is sent under another item's id. A
refusal of the copy itself at a swap holds for all of them, as the refusal table gives it for one item:
`copy_older_than_original` means one fresh upload, which every sharing item then uses; `copy_missing`,
`copy_shape_differs` and `copy_not_narrower` fail every sharing item with that code, and nothing is uploaded again.
Whether
a page swap is worth setting is decided for each page by itself (below).

1. **The name.** `from-{media id}-{stem}`, with `-w{width}` added for a page copy. The stem is the last part of the
   item's `source_url` without its extension, in lower case, with every character other than `a` to `z`, `0` to `9`
   and `-` made a hyphen, 60 characters at most, and `image` when nothing is left.
2. **Look for a copy first,** except for an item placed under "Work it, with a fresh copy": upload a new one for
   it (step 5) without looking. WordPress adds a counter to its name; the newest is the one to use.

   ```
   api_get("{wp}/media", {"search": "from-{media id}", "per_page": 100,
                          "_fields": "id,mime_type,source_url,date_gmt,media_details"})
   ```

   A file is the copy when its `mime_type` is `image/webp` and its file name is the name from step 1
   (`from-{media id}-{stem}` for a site copy, `from-{media id}-{stem}-w{widths[0]}` for a page copy), either exactly
   or followed only by WordPress's own endings: `-scaled`, a counter (`-1`), a size (`-1024x768`). Compare from the
   front and never strip the name first: a stem may itself end in `-1`. A site copy's name never goes on with
   `-w{digits}`: that is a page copy. Go by the name, not by `media_details.width`: WordPress
   shrinks a copy wider than 2560 px and reports the shrunk width. Several match: take the newest `date_gmt`. Use
   it; the plugin decides whether it is fresh. Refused as `copy_older_than_original` at
   the swap: upload a new one, once.
3. **Read each original that has no copy:**
   `api_get("{wp}/media", {"include": "1,2,...", "per_page": 100, "_fields": "id,mime_type,source_url,media_details,alt_text"})`.
   **The alt text you copy comes from this read**, never from memory, from the plan, or from the search in step 2.

   | The original now | Then |
   |---|---|
   | The read does not return it | No upload. The item is `skipped`: "the image is no longer in the media library" |
   | Its `mime_type` is not the plan's (`current`) | No upload. `skipped`: "the file changed since the plan" |
   | Its alt text is over about 1,000 characters | Upload without `alt_text`, and say so in the batch |
   | Otherwise | It joins the batch, with this alt text |

4. **Show the batch** and wait for a typed yes: for each copy, the original's address and size in KB, the new name,
   its width (the original's, or the narrower one with why), the quality, and the alt text that will be copied. On a
   no, every item without a copy is `skipped`, "not approved at the write", and only items whose copy already exists
   go on.
5. **`job_claim(job_id)`**, then for each copy:

   ```
   job_write(job_id, "POST", "media", confirm_route="media", item_id="{item id}",
             body={"source_url": "{the item's source_url}", "convert": "webp",
                   "filename": "from-43495-berlin1-1", "description": "from-43495",
                   "alt_text": "{the original's alt_text}"})
   ```

   - A page copy adds `"max_width": {the item's widths[0]}`. A site copy never sends `max_width`.
   - A PNG adds `"quality": 90`; never send `quality` for a JPEG or a WebP. `alt_text` only when the original has one,
     as plain text.
   - Always the item's own `source_url`. Never a file's bytes, never another address.
   - **Nothing but the keys shown.** No `caption`, `title`, `post`, `status` or `author`, whatever the page or the
     media item says. CADE refuses the upload for any other field.
6. **Keep each copy's id** from the answer.
7. **Print the ledger.**

## Swaps: one first, then the rest

1. **Show every swap as one batch**, the site swaps first, each page swap of an image that has or gets a site swap
   marked "only if it is worth it beside the site-wide copy" ("Is a page swap worth setting", below), and wait for
   a typed yes: for each, its scope ("site-wide, every page that shows
   the image" or "this page only: {link}"), the image (media id, address), the copy (id, name, width) and the flagged
   addresses it covers. A no: those items are `skipped`, "not approved at the write".
2. **`job_claim(job_id)`**, then set **the first one**: a site swap when the batch has any, otherwise the first
   page swap that is worth setting; in either case the first page's main image when it has one. **The first swap
   that is actually set, whatever its scope, is set alone and gets step 3's look** before any other: when the first
   one is refused or gets no answer, the next one takes its place.

   ```
   job_write(job_id, "POST", "seo-toolkit/image-swaps/{media id}",
             confirm_route="seo-toolkit/image-swaps/{media id}", item_id="{item id}",
             body={"copy_ids": [{copy id}], "flagged_urls": [{the item's flagged addresses}]})
   ```

   A `page` item adds `"page_url"`: the page's own `link` from the lookup, which is the item's `page_url` but for
   `www.` or a closing slash (the plugin refuses any other spelling as `page_url_not_canonical`, and CADE takes it
   as the same page). A `site` item never sends one (CADE refuses it). The
   answer has `changed`, `covered` (the flagged addresses the copy now stands in for), `sizes` and `caches` (each
   cache layer, `cleared` or `skipped`: the plugin clears them itself).
3. **Clear what the swap did not** (step 8) when its `caches` holds a `skipped` layer, before any look. **Then look
   at that page** as a visitor (`page-images.md`, "Seeing the page as a visitor"; with `?v=1` after a `skipped`
   layer), then give the person its
   link and ask them to look on a phone and a desktop: "{link} now serves the copy. Look at it before I set the
   rest." Wait for the answer. On anything but "looks right": remove that swap (`{"copy_ids": null}`, as `job_write`
   with the item, plus `page_url` for a page swap), the item is `failed` with what the person saw, and ask whether to
   go on with the others.
4. **Set the rest**, `job_claim(job_id)` first, one at a time, reading each answer: every site swap, then the list
   read once, then each page swap that is worth setting. A page swap is never set before its image's site swap of
   this job was tried.
5. **Read back:** the swaps list once. Each item's swap must be there, in its scope, with its copy, `state` `active`.
   A page swap is the item's when its `post_id` is the page's, or its `page_url` has the same path (whatever the
   scheme, `www.` or a closing slash): the plugin stores the page's own address, not the packet's spelling.
6. **Look at every page the job names**, once, as a visitor, after step 8 for any page a swap answered `skipped` on: the item's own copy must be in the page (its exact file name: `page-images.md`, "Seeing the page as a visitor").
   A site-wide swap is looked for on a page of the job that has no page swap set for the same image, or on one other
   page where the image appears when the person knows one. An item is `done` only when a public page shows its copy
   (or the person, where you cannot fetch, saw it). A site item whose copy no page you can name shows, because a page
   copy wins everywhere you can look, is `done` on the list's `active` state, and the report says it was not seen.
7. **Ask the person to look at each page**, phone and desktop, sliders, galleries and hover effects included, and on
   a sharp desktop screen check the image is not soft. List every page's link, one a line. Wait for the answer
   before you submit. A page that looks wrong: after a yes, remove **this job's** swaps on that page (those it set; a swap an earlier job set, sent again here, is not removed: "An item whose swap is already there"), each as step 3 does
   (`job_write` of `{"copy_ids": null}` with its item, plus `page_url` for a page swap). Never the page rollback
   here: it removes earlier jobs' swaps on the page too and deletes their copies. Those items are `failed` with what
   was seen. A site-wide swap the person blames is removed the same way, and that changes every page: say so first.
   Page items skipped as not worth it beside that site-wide copy stay `skipped`, with the reason changed to "the
   site-wide copy was removed after a look": the narrower copy comes from the same conversion.
8. **Caches.** A swap's answer says which cache layers it cleared. When one answered `skipped`, or the public page
   still shows the original: send the page's cache clear (`job_write(job_id, "POST", "seo-toolkit/cache",
   confirm_route="seo-toolkit/cache", body={"scope": "post", "id": {post id}})`, no `item_id`). The post id: a page swap's `post_id` in the list; for a site item, look the item's page up again
   now (SKILL.md, "Content CADE published"), since a site-wide swap's own `post_id` is null and a session that took
   the job up at `fixes` never ran the plan's lookup. **A page with no post** (a blog index, an archive): send no
   clear and never guess an id. Then read the page again with `?v=1`, and say what was not reached: "Visitors see the change once
   those caches expire or are purged."
9. **Print the ledger.**

## Is a page swap worth setting

Asked for each page item by itself, after the site swaps and the list read, before any page swap is set.

- **This job's site swap of the image was removed after a look:** no page swap. `skipped`: "the site-wide copy
  was removed after a look". The narrower copy comes from the same conversion; a person who wants it all the same
  starts another job.
- **Its image has no site swap that reads `active` in the list** (none planned, or this job's was refused or got
  no answer): nothing to compare. Set the page swap.
- **It has one.** The site swap already serves a WebP on this page, in place of every file with `coverable` true,
  whether or not its own `flagged` names that file. The page copy has to beat what the page would load without the
  page swap. For each flagged address the page item covers, take two sizes, each from `resolve` on the file's
  address (`file.bytes`):
  - **What the page loads now:** for an address with `coverable` true, the site copy's file of the same width: the
    entry of that width in the site swap's `offers` in the list (each entry is one file of the site copy, with its
    `url` and `width`; `resolve` on that `url` gives its bytes). For an address with `coverable` false (an old
    size the site swap leaves alone), or with no offer of its width, the flagged file itself.
  - **What the page swap would serve:** the page copy's widest file narrower than the flagged file (the copy
    itself, or one of its sizes in `media_details.sizes`).
  - **The page copy's file is larger on any address:** not worth it. `skipped`: "the narrower copy is
    {n} bytes larger than what the page loads now at {file name}".
  - **The savings over all its addresses add up to under 10,240 bytes:** not worth it. `skipped`: "the
    narrower copy saves only {n} bytes over the site-wide copy" ({n} the sum). In the pilot a logo's 925 px copy
    was 57,392 bytes beside a 58,502-byte full-size one: three page swaps for 1,110 bytes each.
  - **Otherwise** set the page swap.
- **A `resolve` that fails:** the comparison was not made. Set the page swap and say so in the ledger.
- **A copy left unused:** when every page item of a copy was skipped and no swap in the list has its id in
  `copy_ids`, name it in the report for a person to delete in wp-admin. A copy some swap still holds, an earlier
  session's included, is never called unused.
- The ledger gives each address's two sizes.

**"{link}" is always the page's link,** as SKILL.md, "Every batch of writes is shown first", rule 5 gives it: the
whole address with its scheme, never the path or the title alone.

## When a write is refused or unanswered

| Answer | Then |
|---|---|
| `JOB_NOT_CLAIMED` | `job_claim(job_id)`, then send the same request once more |
| `UPLOAD_CONVERSION_BUSY`, `UPLOAD_IN_PROGRESS`, `SITE_RATE_LIMITED` | Wait as it says, look for the copy by name, then send the identical request. Three times at most |
| `UPLOAD_OUTCOME_UNKNOWN`, or no answer to an upload | Look for the copy by name. Not there: set it aside, and after the wait it names and every other upload, look again and send once more. Then `failed`: "the file may still arrive" |
| `UPLOAD_CONVERSION_NOT_SMALLER` | `skipped`: "already optimised" |
| `UPLOAD_TOO_LARGE`, `UPLOAD_IMAGE_TOO_MANY_PIXELS` | `failed`: "the original is too large to convert". Never another address than the approved `source_url` |
| `JOB_UPLOAD_NOT_FROM_SITE` | `skipped`: "the file is not on the site's own host, or its address redirects" |
| `JOB_WRITE_NOT_THE_ITEMS` on an upload, saying whose file the address is, or that the plugin does not find it or would not say | `failed`, with CADE's message: the plugin does not name `source_url` as the item's media item's file. Send nothing again for that item, and go on with the others. Never try another address or another `media_id` |
| `WORDPRESS_UNREACHABLE` on an upload, saying "nothing was sent. Try again" | The site failed CADE's question about the file, before any upload. Wait 30 seconds and send the identical request, twice at most; then `failed`: "the site did not answer" |
| `PLUGIN_ROUTE_MISSING` on an upload | The site's plugin is older than 0.22.0. **Stop the stage**, `job_release(job_id)`, and SKILL.md, "The undo check" |
| `JOB_UPLOAD_FIELD_NOT_ALLOWED` | `failed`: "CADE refused the upload's fields". Send nothing again for that file. **A second copy refused with this code: stop the stage** and `job_release(job_id)`: the body is at fault, not the file. Print the ledger, say what was sent, and say the job waits at `fixes` |
| No answer to a swap this job sets, or `WORDPRESS_UNREACHABLE` on one (a re-send: "An item whose swap is already there") | Read the swaps list once. Not there: `failed`, "no answer, and the swap is not set". There with the copy: it landed on the site, and counts as set (the first one still gets its look). CADE may hold no accepted write for the item, which `done` needs: send the identical swap once more (it changes nothing). Accepted: go on as for any swap. A lost claim or a rate limit on it: claim or wait, and send again, as their rows say. Any other refusal, or again no answer: `failed`, "the swap is set, but CADE has no record of the write"; the swap stays, and the report says so |
| `copy_older_than_original` | Upload a fresh copy (Uploads, step 5), once, then set the swap again |
| `copy_shape_differs` | `failed`: "the copy's width does not keep the image's shape", with the `widths_that_keep_shape` it lists. Never another width: the approved one is the only one CADE takes |
| `copy_missing`, `copy_not_webp`, `copy_not_ours`, `copy_wider`, `copy_not_same_size`, `copy_not_narrower` | `failed`, with the code. The copy is not one this swap can take |
| `not_smaller` | `skipped`: "the copy is not lighter than what the page loads" |
| `flagged_not_covered`, `flagged_not_this_image` | `failed`, with the addresses it names |
| `page_not_found`, `page_not_on_site`, `page_url_has_query`, `page_url_not_canonical` | `failed`: the plugin does not take the page's address (`page_url_not_canonical` gives the page's own address: name it in the report) |
| `site_full`, `page_full` | `skipped`: "the site (or page) holds as many swaps as it can" |
| `JOB_WRITE_NOT_THE_ITEMS` with any other message, `JOB_ROUTE_NOT_ALLOWED`, `ITEM_NOT_APPROVED` | **Stop the stage.** You tried a write this job does not make. `job_release(job_id)` and say exactly what you sent |
| Anything else | `failed`, with the code and its message. Send nothing again. The same refusal twice running: stop the stage |

Sending again after a lost claim or no answer is not a second try: the site never refused.

## Submit and report

`job_submit(job_id, "fixes", {"outcomes": [...]})`, one outcome per chosen id: `item_id`, `outcome` (`done`, `failed`,
`skipped`), `read_back` and `reason` (always, unless `done`). `read_back` only for an item whose swap this job set or found set:
`matches` when the list holds it `active` and a page shows its copy, or, for the site item of step 6 that no page
you can name shows, when the list holds it `active`; `differs` otherwise. Leave `read_back` out for an item no swap
was ever set for.

Then report, in this order:

1. Anything that stopped the stage, first.
2. **The link of every page that now serves a copy**, one a line, whole and with its scheme. Then each swap: scope,
   image, copy (name, media id, width), what it saves by Google's estimate, and "look at the page". For a page whose
   cache was not cleared, say so here, with the `?v=1` address.
3. **Every copy uploaded, by name and media id**, including one whose swap failed or was not approved. A copy no swap
   uses was uploaded for nothing: list it apart, "not used by any swap; safe to delete in wp-admin, Media". Never
   delete it from here (`page-images.md`, "Undo").
4. **How to undo:** "roll back the PageSpeed fixes on {page}" (or one image, or the whole site) removes the swaps
   and deletes their copies; "switch off the PageSpeed fixes on {domain}" turns every swap off at once and keeps them.
   Neither needs a job or a wp-admin login; both need a cade-mcp admin.
5. What failed or was skipped, with the reason.
6. What needs a person, with its steps.
7. That the effect shows at the site's next PageSpeed test. Promise nothing about scores.

`pagespeed_page(domain, page_id, strategy)` measures one page once (`page_id` from
`api_get("/domains/{domain}/pagespeed-pages")`). Use it only when an admin asks, on one changed page, once per
device, and say beside the numbers "one measurement is not a run". Never start a full run in its place.
