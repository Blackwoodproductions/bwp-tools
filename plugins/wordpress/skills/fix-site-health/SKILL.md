---
name: fix-site-health
description: Fix a CADE domain's SEO audit (Site health) findings on its WordPress site - read the latest run, sort each finding into what a WordPress write can fix and what needs a person, then fix one finding at a time after the person's yes, record each change with the finding it fixes, and offer a new crawl and audit to confirm. Reads for every operator; writes for cade-mcp admins. Use for "fix the site health of {domain}", "fix the audit findings on {domain}", "what can you fix from the audit", "fix the titles the audit flagged", "were my fixes confirmed". Not page speed (PageSpeed scores and findings are the fix-page-speed skill).
---

# Fixing Site health findings

The SEO audit lists what is wrong with a site. This skill fixes the findings a WordPress write can fix, and lists
the rest for a person. It writes through the WordPress route, so every step of the `manage` skill applies: read
first, show the change, wait for a yes, send it, read it back. Load `manage` for write mechanics, undo and refusals,
and `references/check-fixes.md` before you plan.

A whole-site "audit and fix", with the indexing check and the cache, runs through the `seo-audit` skill, which uses this one for the findings.

## Read the run

```
api_get("/domains/{domain}/audits/latest")
api_get("/domains/{domain}/audits/{id}/findings", {"per_page": 100})
api_get("/domains/{domain}/audits/fixes")
```

- `latest` gives the score, `crawled_at` (how old the evidence is) and the unmeasured checks. A `404 NO_AUDIT_RUN`
  means no audit has run: offer a new run (see Close) and stop.
- Each finding has its check, result, severity, `judgement` (advisory, left out of the score), `fix`, and up to 50
  `pages` with what was seen on each.
- `fixes` lists changes already made, with `state`: `waiting` (no crawl since), `confirmed` or `still_failing`. Skip a
  page that has a `waiting` fix for the same check, and say so. A `still_failing` fix is worth a second look: read the
  page and the finding's detail to see why.

## Find the connection

`api_get("/domains/{domain}/platform-connections")`; use the one whose `platform_type` is `wordpress`, and
`api_get("{wp}")` for its access level. A domain with no WordPress connection gets the plan as a report only: every
finding is listed with its fix for a person, and nothing is written.

Also find out which SEO plugin the site runs (`references/check-fixes.md`, "SEO plugin fields"): it decides whether
titles, descriptions, canonicals and noindex can be written.

## Plan

Sort every finding into one of three groups with `references/check-fixes.md`:

- **I can fix** - every listed page can be fixed with a write.
- **I can fix part** - some pages or some of the fix; say which part needs a person.
- **Needs a person** - with the reason in a few words (the theme, redirects, robots.txt, the server, no SEO plugin,
  an article CADE publishes).

Show the plan as one table, most severe first: check, title, pages, group, and the reason for each manual one. Advisory
findings go in their own short list at the end, marked "only if you ask". Unmeasured checks are not findings: leave
them out.

Ask which findings to start with. The default is the fixable ones, most severe first.

## Fix one finding at a time

For each finding the person picked:

1. **Read every affected page** with `context=edit`: the item behind each URL (`references/check-fixes.md`, "Finding
   the WordPress item behind a URL").
2. **Work out the change** for each page from the finding's `fix` and what the page holds now. Keep everything else
   on the page as it is.
3. **Show it once for the whole finding:** a table of page, field, current value, new value. For content, show the
   changed passage only.
4. **Ask once.** One yes covers the writes listed in that table and nothing else. A new page, field or value needs a
   new yes.
5. **Send each write with the finding it fixes:**

   ```
   api_write("POST", "{wp}/{type}/{id}", confirm_path="{wp}/{type}/{id}",
             body={"confirm_route": "{type}/{id}",
                   "body": {the fields that change},
                   "audit_fix": {"check_id": "4.03", "page_url": "{the page as the finding lists it}",
                                 "summary": "Title shortened from 74 to 58 characters"}})
   ```

   `{type}` is `pages` or `posts`, as the lookup found the item. `summary` is one line, under 300 characters, that a site owner can read: what changed, with the old and new
   value when short. Leave out `page_url` only for a fix that is not about one page. The report lists the change until
   a run confirms it.
   A title, description, canonical or noindex goes through `seo-toolkit/seo-fields/{id}` instead, with the same
   `audit_fix` (`references/check-fixes.md`, "SEO plugin fields").
6. **Read it back.** Check the field holds the new value: a 200 is no proof. For SEO fields compare `effective`. If it
   did not take, say so and move the finding to "needs a person".

Then go to the next finding.

## Close

Say what was fixed, page by page, what was left and why, and what needs a person, with the finding's `fix` text as
the instruction to pass on.

A fix reads `waiting` until a new crawl and audit run. Offer one: `api_write("POST", "/domains/{domain}/crawls",
confirm_path="/domains/{domain}/crawls", body={"refresh": true})` starts a crawl and the audit after it (admins). After
it finishes, `api_get("/domains/{domain}/audits/fixes")` shows each fix as `confirmed` or `still_failing`.

## Never

- Rewrite text for an advisory finding (`judgement: true`), or for a thin page, unless the person asks for it by name.
- Delete anything, install or deactivate a plugin, or change a theme.
- Change a slug without a redirect from the old address in place first.
- Change anything outside the pages the finding lists, or more than its fix needs. One exception: for a link
  finding (1.21, 8.03, 8.05) the fix is a link on another page; name that page in the plan, show its change, and
  change it only after the yes.
- Edit an article CADE published (its `meta` holds a `cadeID`) through the WordPress route: CADE rewrites it on its
  next update. Edit its publication with the `cade` skill instead.
- Send a write without `audit_fix` while fixing a finding, or with a `check_id` the finding does not have.
