---
name: article
description: Write the agent stages of a CADE manual-mode article job - keyword, brief, outline, metadata, draft, and the repair of paragraphs the fact check rejected - from the job's packet and the topical map, using the cade-mcp site and keyword tools, so each stage passes CADE's checks in the first round. Use when a claimed article job's open stage is keyword, brief, outline, metadata, draft or repair, or for "repair the flagged paragraphs on job {id}", "write the brief for job {id}", "fix the outline findings", "why did the draft fail its checks". Claiming, submitting and batches are manual:work-jobs; choosing a pool keyword is manual:keywords; choosing a map page is in this skill.
---

# manual: article

An article job has ten stages. You write five (`keyword`, `brief`, `outline`, `metadata`, `draft`), and `repair` when the fact check rejects a rewrite. CADE runs the other four: `media` makes the images, `rewrite` humanizes the draft and fact-checks every rewrite, `finish` puts the final text together and formats it, `publish` publishes. The packet's `stage.output_schema` is the contract and wins over this skill. This skill says how to pass the checks.

**Every stage** keeps to `context.site`:
- Its `facts` are the only claims you may make about the business.
- Write in its `language`, `writing_tone` and `point_of_view`, and use its `key_phrases`.
- Never use anything in `topics_to_avoid`, `claims_to_avoid` or `phrases_to_avoid`.

## keyword

- `context.fixed_keyword` set: copy it exactly (a BRON or target keyword) and write the rest around it. When it is a ready page's main search, `planned_pages` lists that page alone: name it. A fixed keyword that is no page's main search is written as it is; do not choose another page or keyword.
- No `context.fixed_keyword`: choose a page of the topical map (below), or a keyword with `manual:keywords`.
- `questions`: 3 to 12 that the article answers, from `keyword_serp`'s `people_also_ask` and `keyword_suggest(questions=true)`. The outline must answer each one word for word, so phrase them as you will answer them.
- `questions_for_later`: real questions that deserve a page of their own.
- `supporting_keywords`: up to 10, each a candidate or a phrase `keyword_check` passed.
- `rationale`: one or two sentences for the reviewer.
- The checks refuse a topic the site avoids and a near-duplicate of a past article. Run `keyword_check(domain, keyword)` before you submit.

### Choosing a page from the topical map

When the packet has `planned_pages`, the domain is written from its topical map. Each entry is a page ready to write, best first, at most 10: `planned_page_id`, `main_search`, `cluster`, `role`, `demand`, `waiting_links`, `searches` and `covered_stages`. `context.rules` repeats these rules. A packet without `planned_pages` is a domain that is not written from the map: choose the keyword as above.

- Take the first page unless it does not fit the business now. Set `planned_page_id` to its id and `keyword` to its `main_search`, exactly. The page's article is written for that search.
- Take a later page, or none, only with `page_choice_reason`: one sentence for the reviewer. Without it the check refuses the stage.
- `buyer_stage` is required once you choose a page, and it is your judgement, not CADE's. Use one of `problem`, `learning`, `rules`, `comparing`, `cost`, `provider`, `before_after`, `outside`. Prefer one the page's `covered_stages` lack: those are the stages its sibling pages already serve. `outside` is for a page off the buying path.
- No page, by choice or because none is ready: leave out `planned_page_id`. `pool_reason` says why the list is empty (`no_map`, `all_written`, `parents_not_live` or `kept_for_funnel_pages`; null when pages are listed). Take the keyword from `context.keyword_candidates`. A keyword that is already a search of the map is refused: its page decides where it is written.
- Put `supporting_keywords` from the page's `searches` where they fit. The business-fit check lets the chosen page's searches through.
- When you submit, CADE reserves the page for this job. If another job took it meanwhile, the answer is a finding with `check` `page_taken` on `planned_page_id`. Nothing was stored and no round was used: choose another page from `planned_pages`, or none, and submit again.

To look past the packet, `next_pages(domain)` lists the ready pages in the packet's order and reserves nothing. It leaves out a page this job already holds, and its answer is shaped differently (`pages`, `empty_reason`, `cluster_label`, `parent_page_id`). `topical_map(domain)` reads the whole map in force: foundation, clusters, every page with its state, role and buyer stage, and the links. It answers 404 `NO_TOPICAL_MAP` when the domain has none.

## brief

- `content_type`: one of `context.content_types`. When the list holds one type, the keyword has a template: use it.
- `sources`: the external pages the article relies on, at most `context.external_links_max`. Find them through `keyword_serp`, then read each one before you write its keypoints, with `serp_page(domain, keyword, rank)` or your own web search. CADE fetches every source and refuses it when:
  - the page is down, blocked or empty;
  - the page belongs to a competitor, or doesn't inform the reader;
  - the page has nothing citable;
  - a keypoint says something the page doesn't.

  Prefer the non-aggregator results. Never invent a URL.
- `internal_links`: each `url` copied exactly from a `site_search(domain, q)` hit. CADE refuses a page it doesn't know. A required link's `url` is copied from `required_links` instead, even when site search does not return it. Read a hit with `site_page(domain, page_id)` when you need what the page says.
- Writing a planned page: `context.planned_page` holds `main_search` (the keyword), `other_searches` (work them in where they read naturally), `source_context` (what to write for), `sections` and `required_links`. Each required link is `{url, anchor_hint, reason}`, a planned link to a page that is live now. Put every one in `internal_links` with its `url` as written, or in `links_left_out` as `{url, reason}`. The check refuses a required link in neither, and a `links_left_out` address that is not a required link.
- Leave a link out only when it does not fit this article. Give one sentence on why. A `border` link names a topic with its own page: mention it briefly and link it, don't cover it, so it usually fits.

## outline

- `sections`: an introduction, the body sections, a conclusion. Each `id` is unique and short (`intro`, `cost`, `aftercare`); `level` is 2 or 3.
- Every keyword-stage question appears, exactly as written there, in one section's `questions`.
- `points`: one sentence each, with `basis` set to a source URL from the brief or a site page. The check reads only the brief's source summaries and keypoints and `context.site.facts`, never a site page's text: a detail from a site page passes only when the facts state it too. Drop any point they don't fully state.
- `links`: URLs from the brief's `sources` and `internal_links` only, each with the anchor you will write. A required link whose page went live after the brief may also be added.
- Writing a planned page: give each entry of `context.planned_page.sections` one heading that covers its searches, and set that heading's `planned_section` to the `section_id`. Each map section is covered by exactly one heading. Put each required link the brief kept in the `links` of the section it fits. Word each anchor near its `anchor_hint`, and vary them: the search itself, part of it, a plain phrase. A required link whose page went live after the brief is optional.
- `title`: one line, containing every word of the keyword, and not a question.
- When `context.template_lines` is set, the content type has a template, described in `context.template`. Give each section the `template_line` it fills, copied exactly from `context.template_lines`, and fill every line once: the page then renders the template's blocks (answer box, cards, steps, FAQ) instead of plain text.
- `images`: exactly one per entry of `context.image_slots`, with `slot` copied from it. Give a `section_id` from the outline and a `prompt`, `alt` and `caption`.
- The check refuses an outline that repeats a past article's. Find a different angle, or release the job.

## metadata

- `description`: at most 160 characters. `slug`: lowercase words joined by hyphens, at most 75 characters.
- `categories` and `tags`: when the packet lists them, use only those. When it lists none, give one broad category and up to three tags, named as a reader would name them.

## draft

- `sections`: one per outlined section, with the same `id`, in the same order.
- `body` is Markdown, with no heading (CADE takes it from the outline) and no HTML.
- Keep each section within 10% of its `word_count`, make its points, and answer its questions. Claim nothing the outline's points don't carry.
- Links: only the section's outlined links, as `[anchor](url)`. The anchor must describe the linked page. A required link the outline put in a section must appear in that section's body at the outline's address, or the check refuses the draft.
- Include every disclaimer in `context.site.required_disclaimers` where a reader will see it.
- Leave `faq` and `summary` null: the packet doesn't say yet when a site wants them. Send no `feedtext` key: the group's topical index is a job of its own.

## repair

After `draft`, CADE makes the images and runs `rewrite`. When the fact check rejects a rewritten paragraph, the job waits again at `repair`; when it rejects none, the stage closes itself and you never see it. `context.repair.paragraphs` lists each rejected paragraph: `id`, `section`, `draft` (your wording), `rewrite` (the humanized wording that was rejected), `fix`, `restore`, `issues`.

For each paragraph, start from `rewrite`, not from `draft`:
- Change only the sentences in `fix`, so each no longer has its `problem`.
- Put every point in `restore` back, in one sentence each.
- `issues` holds what the check found when it could name no sentence: fix that with the smallest change.
- Copy every other sentence unchanged. Rewriting the whole paragraph loses the humanized wording and fails more checks.
- Keep every link of `draft`, in the same order, with the same anchor and URL, and add none.
- Keep the draft's numbers, brand terms and keyword. Add no fact.
- One plain paragraph of Markdown: no list, no heading, no line break, no HTML, no image.

Submit `{"paragraphs": [{"id": …, "text": …}]}` with every listed paragraph on every submission, also the ones that passed the last round. A finding's `field` names its paragraph (`paragraphs[12]`).

- The third round with findings doesn't go to a person: CADE keeps the repairs that passed and puts each failing paragraph back to your draft wording.
- If the submission fails because the fact check could not run, nothing was stored and no round was used. Submit the same repairs again a little later.

After `repair`, CADE runs `finish` and `publish`. A reviewer may still reopen one of your stages with a note, and that note comes first in the next packet.
