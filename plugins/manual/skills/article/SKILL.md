---
name: article
description: Write the agent stages of a CADE manual-mode article job - keyword, brief, outline, metadata, draft, and the repair of paragraphs the fact check rejected - from the job's packet, using the cade-mcp site and keyword tools, so each stage passes CADE's checks in the first round. Use when a claimed article job's open stage is keyword, brief, outline, metadata, draft or repair, or for "repair the flagged paragraphs on job {id}", "write the brief for job {id}", "fix the outline findings", "why did the draft fail its checks". Claiming, submitting and batches are manual:work-jobs; choosing the keyword is manual:keywords.
---

# manual: article

An article job has ten stages. You write five (`keyword`, `brief`, `outline`, `metadata`, `draft`), and `repair` when the fact check rejects a rewrite. CADE runs the other four: `media` makes the images, `rewrite` humanizes the draft and fact-checks every rewrite, `finish` puts the final text together and formats it, `publish` publishes. The packet's `stage.output_schema` is the contract and wins over this skill. This skill says how to pass the checks.

**Every stage** keeps to `context.site`:
- Its `facts` are the only claims you may make about the business.
- Write in its `language`, `writing_tone` and `point_of_view`, and use its `key_phrases`.
- Never use anything in `topics_to_avoid`, `claims_to_avoid` or `phrases_to_avoid`.

## keyword

- `context.fixed_keyword` set: copy it exactly (a BRON or target keyword) and write the rest around it. Otherwise choose one with `manual:keywords`.
- `questions`: 3 to 12 that the article answers, from `keyword_serp`'s `people_also_ask` and `keyword_suggest(questions=true)`. The outline must answer each one word for word, so phrase them as you will answer them.
- `questions_for_later`: real questions that deserve a page of their own.
- `supporting_keywords`: up to 10, each a candidate or a phrase `keyword_check` passed.
- `rationale`: one or two sentences for the reviewer.
- The checks refuse a topic the site avoids and a near-duplicate of a past article. Run `keyword_check(domain, keyword)` before you submit.

## brief

- `content_type`: one of `context.content_types`. When the list holds one type, the keyword has a template: use it.
- `sources`: the external pages the article relies on, at most `context.external_links_max`. Find them through `keyword_serp`, then read each one before you write its keypoints, with `serp_page(domain, keyword, rank)` or your own web search. CADE fetches every source and refuses it when:
  - the page is down, blocked or empty;
  - the page belongs to a competitor, or doesn't inform the reader;
  - the page has nothing citable;
  - a keypoint says something the page doesn't.

  Prefer the non-aggregator results. Never invent a URL.
- `internal_links`: each `url` copied exactly from a `site_search(domain, q)` hit. CADE refuses a page it doesn't know. Read a hit with `site_page(domain, page_id)` when you need what the page says.

## outline

- `sections`: an introduction, the body sections, a conclusion. Each `id` is unique and short (`intro`, `cost`, `aftercare`); `level` is 2 or 3.
- Every keyword-stage question appears, exactly as written there, in one section's `questions`.
- `points`: one sentence each, with `basis` set to a source URL from the brief or a site page. The check reads only the brief's source summaries and keypoints and `context.site.facts`, never a site page's text: a detail from a site page passes only when the facts state it too. Drop any point they don't fully state.
- `links`: URLs from the brief's `sources` and `internal_links` only, each with the anchor you will write.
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
- Links: only the section's outlined links, as `[anchor](url)`. The anchor must describe the linked page.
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
