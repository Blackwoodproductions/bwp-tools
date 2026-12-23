---
name: seo-audit
description: Work a CADE Assistant audit job (task type assistant_audit) on a domain's WordPress site - start it after the person's yes or claim the job they name, then write its three stages - checks (what keeps up to 10 pages out of Google, and what the SEO plugin holds), plan (each change with its current and new value, indexing blockers first), approved in the chat or in the dashboard while the job is watched, and fixes (each chosen item written with the job named, blockers first, read back). No Site health, no crawl. Reads for every operator; fixes for the operator who holds the job's claim. Use for "audit {domain}", "audit and fix {domain}", "run an SEO audit on {domain}", "full SEO check of {domain}", "start an assistant audit on {domain}", "work assistant audit job {id}", and when a claimed job's task type is assistant_audit. Site health findings are fix-site-health; page speed is fix-page-speed; a Search Console audit is the seo-gsc-wizard plugin.
---

# The Assistant audit job

An Assistant audit (`assistant_audit`) is a CADE job with three stages, all yours: `checks`, `plan` and `fixes`. CADE checks each submission and gates each write. The site changes only between the plan's approval and the `fixes` submission, and only for the items a person chose.

The job is not Site health: it starts no crawl, reads no audit run and sends no `audit_fix`. Site health findings are `fix-site-health`.

Load each skill when its stage needs it: `manage` (the connection `{wp}`, write mechanics, CADE's codes), `indexing-blockers`, `seo-fields` and `clear-cache`. Claiming, `job_submit`'s statuses and watching a job follow `manual:work-jobs` when that plugin is installed.

## Start

- **A job id** ("work assistant audit job {id}", or a run the person started in the dashboard): `job_claim(job_id)`.
- **"Audit {domain}":** first `jobs_list(task_type="assistant_audit", domain="{domain}", state=null)`. An audit that has not finished is the run: claim it when it waits, or say where it waits. Otherwise ask "Start an Assistant audit on {domain}?", naming any pages the person gave, and after a yes:

  ```
  jobs_start(task_type="assistant_audit", domains=["{domain}"], confirm_count=1, options={"pages": [...]})
  ```

  `options.pages` holds up to 9 addresses of the domain that the person named, checked beside the home page; leave `options` out when there are none. `created` or `skipped` (an audit already open): claim its `job_id`. `refused`: see Refusals.

The job waits for an assistant on any domain, manual or automatic, and never for a site profile.

**The packet.** `notes` first, then `findings` when you resubmit. `context.rules` are the stage's rules, `context.named_pages` the pages the job names, at `plan` `context.system_articles` the checked pages CADE published (never a plan item: they change through their own publication), and at `fixes` `context.chosen` the items a person chose. `approved.checks` and `approved.plan` are the earlier stages.

## checks

Read the site; write nothing.

1. **Pick the pages, 10 at most:** the home page, every page in `context.named_pages`, then the newest published item of each public post type until there are 10. The post types are the keys of `page_counts` in `api_get("{wp}/seo-toolkit/seo-settings")` (`pages` and `posts` when that route does not answer); `api_get("{wp}/types")` gives each one's `rest_base`, and `api_get("{wp}/{rest_base}", {"per_page": 1, "_fields": "id,link"})` its newest. Say which post types were left out.
2. **Indexing:** `indexing-blockers` steps 1 to 3 on those pages: one outside view for all of them, one diagnostics call per page, then its verdict test.
3. **SEO plugin:** `seo-toolkit/seo-settings` for the site and `seo-toolkit/seo-fields/{id}` for each page, read as `seo-fields` reads them. A page with no post behind it (a home page that lists posts, an archive) takes its fields from the outside view.

Output:

- `pages[]`: `url`; `verdict` `blocked` for the test's rows 1 to 4, `indexable` for rows 5 and 7, `unknown` for row 6 or a page not checked; `confidence` `confirmed`, `likely` or `unproven`; `cause` in one sentence; `cause_owner` (the plugin's name, the theme, a WordPress setting or the server); `seen_outside`; `seen_inside`.
- `outside_view`: `script` when a shell ran the script, `thin` when you fetched the pages yourself.
- `seo_plugins`: the SEO plugins found active; `[]` for none, each name for `several_seo_plugins`.
- `settings[]`: `name` as `seo-settings` gives it, `value` as text, and `note` when it works against the site (tag archives indexed, a title template without the site name, no sitemap).
- `fields[]`: per page, `url` and the `title`, `description`, `canonical` and `robots` it prints, with `note` for one missing, too long or wrong.
- `site_plugin_routes`: the `seo-toolkit/` routes that answered. One that answered `PLUGIN_ROUTE_MISSING` or `ACCESS_LEVEL_TOO_LOW` is left out; say in `seen_inside` what view is missing.

## plan

One item per change, each with its exact value. Blockers first: a title does nothing on a page Google cannot index.

| `group` | Changes | `field` |
|---|---|---|
| `blocker` | A confirmed or likely blocker | `robots_index` on a page, `noindex.{type}` to `false`, `blog_public`; or what a person changes where no route here reaches (a firewall, a robots.txt file, a maintenance plugin, a plugin to deactivate) |
| `seo_field` | One page's SEO field | `title`, `description`, `canonical`, `robots_index`, `social_title`, `social_description` |
| `setting` | One site-wide SEO setting | its `seo-settings` name: `noindex.tag`, `title_template.post`, `separator`, `sitemap.enabled` |

Each item:

- `id`: short and unique (`b1`, `f1`, `s1`). `page_url`: a page from `checks`, or `null` for the whole site. `summary`: one line under 300 characters that a site owner can read.
- `current`: the value now (`effective` for a field), `null` for none. `proposed`: the value to write, as text (`"false"`, `"|"`). A title runs 50 to 60 characters and a description 140 to 160, from the page's own text.
- `held_by`: the blocker item a change waits on. A site-wide blocker (`blog_public`, a post type's noindex) holds every page it covers. It takes one id: when several blockers cover the page, name one; the fixes wait on all of them.
- `hides_pages`: for any `noindex.…` setting set to `"true"`, how many pages leave search: `page_counts` for a post type (`"34 posts"`), the `total` of `api_get("{wp}/tags", {"per_page": 1})` for tag pages, else what it covers (`"every date archive"`).
- Never `warning` or `approval`: CADE writes them.

`needs_person[]` (`page_url`, `reason`, `instruction` step by step) holds what no write here changes: each blocker a person clears, a second SEO plugin or none, Rank Math's unfinished setup wizard, an article CADE published (it changes through its publication). Each unproven verdict adds a line to `search_console_checks[]`, as `indexing-blockers` asks.

When the packet has `locked_pages`, follow its rule. It covers every page of the site's own, listed there or not: propose no change to one but schema, with `field` reading `schema`, `JSON-LD` or `structured data` and only words for its kind, such as `local_business_schema`. Put what a person should know about these pages in `needs_person`. Every `title_template.*`, `description_template.*` and `noindex.*` change goes to `needs_person` too, as it changes every page. So does, with no `page_url`, a `seo_field` item or a change to a title, description, canonical, robots, social or focus keyword field, content, headings, text, images, links, redirects or slugs. `separator`, `organization.*`, `sitemap.*`, `robots.txt` and `blog_public` are still yours, with no `page_url`.

### Approval

Show the plan as one table (id, group, page, field, now, new, held by), then `needs_person` and the Search Console checks. Ask how the person approves it:

- **In the chat.** They name items, a group ("the blockers"), all, or none. Submit the plan with `"chat_approval": {"chosen": [ids]}`. CADE answers `approved`, with `next_packet` for `fixes`. `[]` approves the report only: `fixes` is skipped, the job ends and `next_packet` is `null`.
- **In the dashboard.** Submit the plan without `chat_approval` and say: "Approve it in the dashboard (Jobs, or Audit Tools → Assistant audit), I'll watch." It lands `in_review`: watch the job as `manual:work-jobs` says. On `"turn":"agent"`, `job_claim(job_id)` and go on at `fixes`; on `"turn":"ended"`, report what `job_get` says. Where you cannot watch, the person comes back with "work assistant audit job {id}".

Before you submit without `chat_approval`, `api_get("/jobs/{job_id}")`. When its `plan` stage has `auto_approves: true`, staff opted the domain in: CADE approves the plan at once with every `blocker` and `seo_field` item, never a `setting`, an item with `hides_pages`, or a `robots_index` item of any group whose `proposed` noindexes the page (`noindex`, `false`), and answers `auto_approved` with the `fixes` packet. Tell the person before you submit.

`fixing`: fix the findings and submit again. If a fix changes an item the person chose in the chat, show it and ask again first.

## fixes

`context.chosen` lists the items to make and `approved.plan.items` their values, as a person may have edited them in the dashboard. The approved plan is the person's yes for each chosen item, and only for its `proposed` value: make each through its skill's read, send and read-back steps, without that skill's own yes.

1. **Blockers and settings,** one write per item.
2. **One whole-site cache clear** when a site-wide write was made and pages still show the old version from outside.
3. **Recheck each blocker** on one page it blocked: one diagnostics call and the outside view for that path. `rechecked` is `clear` or `still_there`.
4. **The `seo_field` items.** One held by a chosen blocker goes ahead only once every chosen blocker that covers its page, its `held_by` among them, is `done` or `done_by_person` with `rechecked: "clear"`; otherwise it is `skipped` ("waits on b1"). One whose blocker the person left out goes ahead: say it shows in Google only once the blocker is cleared.

Every write is a `job_write(job_id, method, route, confirm_route, item_id, body)`, never `api_write`. Where a skill's step sends `api_write(method, "{wp}/{route}", …, body={"confirm_route": "{route}", "body": {…}})`, send `job_write` with the same method and route, the item's id, and the inner `body`. It goes to the job's own site, and CADE sends it only while you hold the job at `fixes` and the plan chose the item:

```
job_write(job_id="{job_id}", method="POST", route="seo-toolkit/seo-fields/{id}",
          confirm_route="seo-toolkit/seo-fields/{id}", item_id="f3",
          body={"version": "{version}", "fields": {"title": "..."}})
```

| Item | How |
|---|---|
| `seo_field`, a page's `robots_index` blocker | `seo-fields` page steps 1, 2, 5 and 6 |
| `setting`, a `noindex.{type}` blocker | `seo-fields` settings steps 1 and 3, with `page_counts` for a noindex |
| `blog_public` | `manage`: a `settings` write of `{"blog_public": 1}` |
| A blocker a person clears | Give them the `needs_person` steps, wait, recheck: `done_by_person` |
| The whole-site clear | `clear-cache` steps 1 to 3, then `job_write(job_id, "POST", "seo-toolkit/cache", confirm_route="seo-toolkit/cache", body={"scope": "all"})`, no `item_id` |

Each chosen item gets one outcome:

| `outcome` | When |
|---|---|
| `done` | The site accepted the write and it reads back as `proposed` (`read_back: "matches"`) |
| `failed` | Refused, or accepted but reads back otherwise (`read_back: "differs"`); `reason` says what. Never retry |
| `skipped` | Not attempted; `reason` says why |
| `done_by_person` | The person made the change |

Submit `fixes` with `outcomes[]`, `rechecked` on each blocker. Then report from `job_get` (a finished audit's `job_status` reads `published`): each change page by page with its before and after (the before value is what the write replaced: the answer's `previous`, or for `blog_public` the read just before it; it is the undo, a plain write after a yes, outside the job), what failed or was skipped and why, `needs_person` with its steps, and the Search Console checks.

## Unattended runs

When the prompt says "This is an unattended run", `manual:work-jobs`' rules hold, and:

- Submit the plan without `chat_approval`. `in_review`: write the `RESULT` line and end. `auto_approved`: go on to `fixes`.
- Every site write is a `job_write` for the claimed job; the setup does not allow `api_write`.
- With no shell, `outside_view` is `thin`.
- A blocker a person clears is `skipped` ("a person clears it").

## Refusals

| Answer | Means, and next step |
|---|---|
| `refused`, `no_wordpress_connection` | The domain has no WordPress connection: nothing to audit |
| `refused`, `start_limit` | Three audits were started on the domain today (UTC). Work the open one, or start tomorrow |
| `refused`, `url_off_domain` | A named page is not the domain's: drop it and ask again |
| "Other operators have a migration open on {domain}" (an older connector: "are migrating {domain}") | Nothing was sent. `force=true` only when the person says the hand-over is agreed |
| "A cutover stage nobody owns is running on {domain}" | Nothing was sent. Say so and stop. Never `force=true` for it, even when asked, though the refusal mentions it |
| 409 `JOB_NOT_CLAIMED` | You do not hold the job at `fixes`: the lease ran out, another seat took it, or the plan is not approved yet. Nothing was sent. `job_claim(job_id)` once and send again; on `claimed`, stop |
| 409 `ITEM_NOT_APPROVED` | The item is not in `context.chosen`, or a write other than the cache clear named no item. Nothing was sent; never send it another way |
| `job_write` refused by cade-mcp | Nothing was sent. `confirm_route` must repeat `route` and every write but the cache clear names its item: fix the call. The site has no WordPress connection or several: `job_release(job_id)` and say so |
| A finding at `job_submit` | It names the field and the fix: the home page missing, a page not checked or off the domain, an article CADE published, a canonical off the domain, `hides_pages` missing, `held_by` not a blocker, `approval` sent, an outcome missing or extra, a `done` with no accepted write, a held item done too soon. Fix it and submit again |

## Never

- Start an audit without the person's yes.
- Start a crawl, read Site health, send `audit_fix` or humanize inside the job.
- Write to the site before the plan is approved, for an item not chosen, or with a value other than its `proposed`.
- Send a site write other than `job_write` while you hold the job.
- Send `chat_approval` without the person's choice in this chat, or in an unattended run.
- Deactivate a plugin, or edit robots.txt, a firewall or a server file: a person does.
- Run the indexing script in a loop or for more than 10 pages, or clear the whole site for a page change.
