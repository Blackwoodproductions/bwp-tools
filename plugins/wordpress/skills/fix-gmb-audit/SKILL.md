---
name: fix-gmb-audit
description: Work a CADE GMB audit job (task type gmb_audit), a Google Business Profile audit of one location of a domain - start it after the person's yes or claim the job they name, then write its three stages - checks (judge each rubric check against the gathered profile snapshot and the landing page, filling gaps from search or a signed-out browser), plan (each change grouped by who can act, compliance first, with the trade-off for a name, address or hours change), approved in the chat or in the dashboard while the job is watched, and fixes (each chosen site item written with the job named and read back; each profile item left to a person as a to-do list, never written, never marked done). Google is never written to. Staff only for now (the agent connector). Use for "audit the Google Business Profile of {domain}", "GMB audit of {domain}", "fix the GMB audit of {domain}", "start a GMB audit on {domain}", "work GMB audit job {id}", and when a claimed job's task type is gmb_audit. A website audit is seo-audit; Site health findings are fix-site-health.
---

# The GMB audit job

A GMB audit (`gmb_audit`) checks one Google Business Profile of the domain's business against a rubric, plans the changes, and makes the ones on the website. On a profile connected to Google you also write the low-risk profile fields the person chose (`profile_write`); a person makes every other change on the Google profile, and nothing you do marks one of those done.

It has three stages, all yours: `checks`, `plan` and `fixes`. Before the first one CADE runs a gather step that reads the profile's public data and stores it as the job's `snapshot`. CADE checks each submission and gates each write. The site changes only between the plan's approval and the `fixes` submission, and only for the `site` items a person chose.

Load each skill when its stage needs it: `manage` (the connection `{wp}`, write mechanics, CADE's codes), `seo-fields` (a page's title and description), `clear-cache`. Claiming, `job_submit`'s statuses and watching a job follow `manual:work-jobs` when that plugin is installed. The job is staff-only for now: a customer connector does not list or claim it.

## Start

- **A job id** ("work GMB audit job {id}", or one started in the dashboard): `job_claim(job_id)`.
- **"Audit the Google profile of {domain}":** first `jobs_list(task_type="gmb_audit", domain="{domain}", state=null)`. An audit that has not finished is the run: claim it when it waits, or say where it waits. A job that reads `queued` or `processing` has no stage yet and cannot be claimed (CADE answers `NOT_FOUND`): the gather is still running, so wait. Otherwise ask "Start a GMB audit on {domain}?", naming the location and keywords the person gave, and after a yes:

  ```
  jobs_start(task_type="gmb_audit", domains=["{domain}"], confirm_count=1,
             options={"location": "{place id}", "keywords": ["bakery near me"]})
  ```

  `location` is the profile's place id; leave it out when the domain has one profile, and CADE finds it by the business name and address and keeps it only when its website is on the domain. `keywords` are up to 5 searches that find the profile's local rivals; leave them out and CADE uses the domain's tracked local-pack keywords. `created`: claim its `job_id` once it waits. `skipped`: an audit of that location is open, so claim that one. `refused`: see Refusals.

A domain may hold one audit per location. It needs no WordPress connection to start.

**The packet.** `notes` first, then `findings` when you resubmit. Everything else is under `context`:

| Key | Holds |
|---|---|
| `site` | The site's business facts and writing rules |
| `rules` | What the stage asks for, as sentences |
| `snapshot` | `gathered_at`, `connection`, `pack_positions`, `unknown`, and when found `profile`, `reviews` and `competitors` |
| `rubric` | Every check: `id`, `group`, evidence `kind`, `score`, `note`, `snapshot_field` |
| `plan_fields` | Every field a plan item may name, with its `kind`: `profile`, `site` or `never` |
| `wordpress` | `true` when the domain has a WordPress connection |
| `chosen` | At `fixes` only: a list of `{id, group}`, not bare ids |

`approved.checks` and `approved.plan` are the earlier stages. A rubric `score` is a surveyed expert opinion, never a measured effect: do not quote one as a promise of ranking.

## Find the connection

At `fixes` the site items need one, and `context.wordpress` says whether there is one. Read it at `checks` too, so the plan says early what will wait.

`api_get("/domains/{domain}/platform-connections")`; use the one whose `platform_type` is `wordpress`, then `api_get("{wp}")` for its access level. With none: say so, and tell the person to connect WordPress from the Connect WordPress notice in the dashboard (Audit Tools → GMB audit, or the Jobs drawer). Do the profile items, then `job_release(job_id)` so the stage stays open for when they connect. If they do not want to connect, submit the site items as `skipped` ("no WordPress connection") and the job finishes.

## checks

Read; write nothing.

1. **Read the snapshot.** `connection` is `public` (a profile was found: `profile` holds each field with its `value` and `source`, `reviews` the rating, `count`, `last_30_days`, `with_text_share` and `replied_share` when the review data could be read, `competitors` the local rivals) or `none`. A `none` snapshot lists every field in `unknown` and holds only `pack_positions`: you look the profile up yourself. `unknown` also lists what a public snapshot lacks, for example `attributes` or `address_shown` when the provider showed no address.
2. **Read the landing page.** The address the profile links to (`profile.website`, else the one you find): `site_search` for it, then `site_page` on the hit, or read it through `manage` with `context=edit` when a connection exists. A profile whose website is on another domain is the `website_forwards` check, failed.
3. **Fill the gaps.** For each field in `unknown`, in this order, and stop at the first that answers:
   - `keyword_serp` and `serp_page` on the business's name and city;
   - the profile's public Maps page in a browser through Playwright, when that plugin is installed: signed out, reads only, the one profile and its competitors, never a login or an edit. Without Playwright, skip this step.

   What you found is `source: "assistant"`. Nothing found: the check is `not_seen`. A `not_seen` check never becomes a plan item.
4. **Judge each rubric check** (`references/check-fixes.md` lists them by group). Give every check in `rubric` a verdict, `not_seen` included; silence is refused, and so is a check outside the rubric.

Output:

- `verdicts[]`: `check` (a rubric id), `group` (`compliance`, `ranking`, `landing_page` or `conversion`, as the rubric has it), `verdict` (`pass`, `fail` or `not_seen`), `seen` (the value judged, empty when `not_seen`), `source` and `note` (up to 300 characters, for example what the rivals use).
- `source` is `owner` or `public` only for a field the snapshot holds. For a field in `snapshot.unknown` it is `assistant`, or the verdict is `not_seen`. It is `null` exactly when the verdict is `not_seen`.
- `landing_page`: the address as you read it. It is on the domain unless `website_forwards` is `fail`.
- `competitors[]`: the names of the businesses you compared against.

Judge with the evidence the rubric gives and no stronger. `review_burst` has no action to propose. `address_showing` is informational: say what hiding the address costs and what showing an unstaffed one risks, and propose nothing.

## plan

One item per failed verdict worth acting on, compliance first. A `not_seen` or `pass` verdict gets no item.

The `field` fixes who acts, and the `group` follows it:

| `field` kind | `group` | Who |
|---|---|---|
| `site` (`seo_title`, `seo_description`, `heading`, `page_name`, `page_address`, `page_phone`, `local_business_schema`, `map_embed`) | `site` | You, on WordPress |
| `profile` (`name`, `address`, `address_shown`, `primary_category`, `additional_categories`, `hours`, `open_status`, `services`, `map_pin`, `phone`, `website_url`, `booking_url`, `description`, `attributes`, `opening_date`, `photos`, `review_replies`, `verification`) | `compliance` when the item answers a compliance check, else `profile` | A person, in Google |

Each item:

- `id`: short and unique, up to 32 characters (`c1`, `p3`, `s2`). `check`: the rubric id of a verdict that failed. `field`: one of `context.plan_fields`. `summary`: one line under 300 characters that a site owner can read.
- `current`: the value now; `proposed`: the exact new value, as text. A title runs 30 to 60 characters and a description 70 to 160; CADE puts a `warning` on one outside that.
- `page_url`: a `site` item's page, on the domain and not an article CADE published. Leave it empty on a profile item.
- `trade_off`: required on a `name`, `address`, `address_shown` or `hours` item. Say what the change gains and what it risks, from Google's rule and the practitioner finding in the check's `note`.
- Never `approval`, `evidence` or `warning`: CADE writes them.

`needs_person[]` holds what no item covers: a profile fix that waits on something (verification, a suspension appeal), a site fix no route reaches (a theme file, a page builder widget), a missing service page.

When the packet has `locked_pages`, follow its rule. It covers every page of the site's own, listed there or not: propose no change to one but schema, with `field` reading `schema`, `JSON-LD` or `structured data` and only words for its kind, such as `local_business_schema`. Put what a person should know about these pages in `needs_person`. A `site` item with no `page_url` changes the landing page. Profile items change Google, not the site.

### Approval

Show the plan in two lists: on the site (id, page, field, now, new), and on the profile, compliance first (id, field, now, new, trade-off). Then `needs_person`. Say which profile items you will write to Google yourself once ticked (`snapshot.connection` is `owner` and the field's `plan_fields` entry has `writable: true`) and that the rest are the person's to-do list, where ticking one only chooses it; nobody can mark those done for them. Ask how the person approves it:

- **In the chat.** They name items, a group ("the site ones"), all, or none. Submit the plan with `"chat_approval": {"chosen": [ids]}`. CADE answers `approved`, with `next_packet` for `fixes`; `[]` ends the job with no `fixes`.
- **In the dashboard.** Submit the plan without `chat_approval` and say: "Approve it in the dashboard (Jobs, or Audit Tools → GMB audit), I'll watch." It lands `in_review`: watch the job as `manual:work-jobs` says. On `"turn":"agent"`, `job_claim(job_id)` and go on at `fixes`; on `"turn":"ended"`, report what `job_get` says. Where you cannot watch, the person comes back with "work GMB audit job {id}".

Before you submit without `chat_approval`, `api_get("/jobs/{job_id}")`. When its `plan` stage has `auto_approves: true`, staff opted the domain in: CADE approves at once every `site` item and no other, and answers `auto_approved` with the `fixes` packet. Tell the person before you submit.

`fixing`: fix the findings and submit again. If a fix changes an item the person chose in the chat, show it and ask again first.

## fixes

`context.chosen` lists `{id, group, field, assistant_writes}` and `approved.plan.items` the values, as a person may have edited them. Work the site items, then the profile items you write, then the person's.

### On the site

Only a `group: "site"` item. The approved plan is the person's yes for each, and only for its `proposed` value: make it through `manage`'s steps 1, 4 and 5 (and `seo-fields` for a title or description), without step 3's yes. `references/check-fixes.md` says how for each check.

1. Read the item behind `page_url` with `context=edit`.
2. Send the write as `job_write`, never `api_write`:

   ```
   job_write(job_id="{job_id}", method="POST", route="seo-toolkit/seo-fields/{id}",
             confirm_route="seo-toolkit/seo-fields/{id}", item_id="s1",
             body={"version": "{version}", "fields": {"title": "..."}})
   ```

3. Read it back. `done` only when it reads back as `proposed` (`read_back: "matches"`); `failed` when the site refused it or reads back otherwise (`reason`; never retry); `skipped` with a `reason` otherwise. When the page still shows the old title from outside, clear the page cache with `clear-cache`.

With `context.wordpress` false, leave every site item for when a connection exists (see Find the connection).

### On the profile, yours

A chosen `profile` item with `assistant_writes: true` is yours: CADE writes it to Google through the owner's connection. One item at a time:

1. Turn the item's `proposed` into the field's value. `description`, `phone`, `website_url`: the text. `opening_date`: `YYYY-MM-DD`. `hours`: `{"mon": ["08:00-17:00"], ...}` for every open day; a day left out is closed, so start from `snapshot.profile.regular_hours` and change only what the item says. `additional_categories`: the full list of category ids after the change; get each id from `profile_categories(domain, search)` and keep the ones the profile has. `services`: the full list after the change, each `{"service_type_id"}` or `{"name"}`; a service left out is removed, so start from `snapshot.profile.services`. `attributes`: `{name: true or false}` for the attributes the item names only.
2. `profile_write(job_id, item_id, field, value)`. It is sent to Google once.
3. Compare `read_back` with what you sent. It matches: `done`, `read_back` "matches". `live_differs` names the field: still `done`, and tell the person Google is reviewing the edit. It differs: `failed`, with what Google holds.
4. `502 GOOGLE_REFUSED`: the profile is unchanged. `failed`, reason Google's status; never send the same value again, and never try another route.

If `proposed` does not say exactly what to write (which category, which hours), ask the person before writing; with no answer, `skipped`.

### On the profile, the person's

Every chosen `compliance` item, and every `profile` item with `assistant_writes: false`, is a person's change. Tell the person where in Google's profile editor the field is (Edit profile, then the section), exactly what to enter, and what the edit can trigger (a category or hours change can show as "pending edits" or ask for verification again; change categories alone, never together with a name or address edit). Then ask whether they did it:

- They did: `done_by_person`.
- They did not, or are not here: `skipped`, `reason` "still to do".
- Never `done`: CADE refuses it.

The next run's snapshot shows whether the profile changed; this run does not tick anything.

### Submit

One outcome per chosen item, each with a `reason` unless `done`. Submit `fixes` with `outcomes[]`, then report from `job_get` (a finished audit's `job_status` reads `published`):

- what was fixed on the site, page by page with before and after (the before value is what the write replaced);
- the profile to-do list in priority order, compliance first, with the check's evidence and the trade-off, and which are `done_by_person` and which still to do;
- what failed or was skipped and why, and `needs_person` with its steps;
- that a new audit will confirm the changes.

## Unattended runs

When the prompt says "This is an unattended run", `manual:work-jobs`' rules hold, and:

- Submit the plan without `chat_approval`. `in_review`: write the `RESULT` line and end. `auto_approved`: go on to `fixes`.
- Every site write is a `job_write` for the claimed job.
- Do the site items only. Every profile item is `skipped`, reason "needs a person": a write to Google waits for an attended run. With no Playwright and no shell the browser step is skipped.

## Refusals

| Answer | Means, and next step |
|---|---|
| `skipped`, `open_job` | An audit of the same location is open: claim `job_id` |
| `refused`, `start_limit` | Three GMB audits were started on the domain today (UTC), whatever the location. Work the open one, or start tomorrow |
| `refused`, `domain_not_found` | CADE has no such domain |
| 404 `NOT_FOUND` on a claim | The gather is still running, the job does not exist, or it is outside your reach: `jobs_list` again |
| 409 `STAFF_JOB` | A customer key: this audit is staff-only |
| 409 `JOB_NOT_CLAIMED` | You do not hold the job at `fixes`: the lease ran out, another seat took it, or the plan is not approved. Nothing was sent. `job_claim(job_id)` once and send again; on `claimed`, stop |
| 409 `ITEM_NOT_APPROVED` | The item is not in `context.chosen`, or a `job_write` named a `compliance` or `profile` item (the message names its group). Nothing was sent. Never send it another way |
| 403 `PROFILE_FIELD_NOT_WRITABLE` | `profile_write` for a `compliance` or `site` item, or a field other than the item's: it is a person's change. Nothing was sent |
| 409 `PROFILE_NOT_CONNECTED` | The audit read public data, or the Google connection gives no token. Nothing was sent: the item is the person's, or `skipped` until Google is reconnected |
| 422 `PROFILE_VALUE_INVALID` | The value is not in the field's shape. Nothing was sent; fix the shape and send once more |
| 502 `GOOGLE_REFUSED` | Google refused the write; the profile is unchanged. `failed`, never sent again unchanged |
| A finding at `job_submit` | It names the field and the fix: a rubric check without a verdict or outside the rubric, two verdicts for one check, a verdict filed under another group than the rubric's, a verdict claiming `owner` data (no owner connection yet) or `public` data for a field in `unknown`, a landing page off the domain, an item whose `check` did not fail, a `field` outside `plan_fields` or not fitting its group, a `never` field, words added to the name, an `address_shown` item that proposes anything but hiding the address, a missing `trade_off`, a `site` item's page off the domain or an article CADE published, `approval` sent, an outcome missing or extra, a profile item marked `done`. Fix it and submit again; the third round with findings hands the stage to a person |

## Never

- Start an audit without the person's yes.
- Write to Google any other way than `profile_write` for a chosen item marked `assistant_writes`, or ask the person to share a login. The browser is signed out and reads only.
- Write the name, address, primary category, open status or map pin, or any `compliance` item: those are a person's, whatever the connection.
- Add words to the business name, even to match a competitor: Google allows the real-world name only. If the name already carries them, flag the risk and the compliant route (a legal rename used everywhere).
- Propose showing an address nobody staffs, or hours nobody serves (24-hour hours that are not true). State what hiding or short hours cost, and name the compliant route.
- Suggest asking for reviews with a reward, or only from happy customers (gating).
- Sell geotagging photos, keywords in review replies, the description or posts, service-area lists, or posting more often as ranking work. The plan has no field for them and CADE refuses one.
- Mark a profile item `done` that you did not write with `profile_write`, or tick one for the person.
- Write to the site before the plan is approved, for an item not chosen, for a profile item, or with a value other than its `proposed`. The same holds for a write to Google.
- Send a site write other than `job_write` while you hold the job.
- Send `chat_approval` without the person's choice in this chat, or in an unattended run.
- Edit an article CADE published (its `meta` holds a `cadeID`): it changes through its publication.
