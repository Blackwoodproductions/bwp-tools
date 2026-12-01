---
name: feedtext
description: Write the feedtext stage of a CADE manual-mode feedtext job - the topical index that ties a BRON work group's articles together, 800 to 1,200 words of Markdown with the group's keywords and links - so it passes CADE's checks in the first round. Use when a claimed job's open stage is feedtext, or for "write the feedtext for job {id}", "fix the feedtext findings", "why were the links refused". Claiming and submitting are manual:work-jobs.
---

# manual: feedtext

A feedtext is a topical index: one article that synthesizes a work group's articles into a single piece. CADE opens the job when the group's articles are stored. After your stage, CADE publishes the text on the group's first article.

The packet's `context`:
- `site`: the business's facts and rules.
- `outlines`: each article of the group (`keyword`, `title`, `sections`). If it is empty, an article of the group is gone: release the job and report it.
- `trending_keywords`, `supporting_keywords` and `questions`: the group's keywords and the questions its trending keywords raise.
- `links`: the special keywords, each `{keyword, url}`.
- `feedtext_type`: `regular`, `money_url` or `clustered_keywords`.
- `money_url`: for `money_url`, the offer page (`keyword`, `url`) and its stored `summary`. When `summary` is null, read the page yourself before you describe it, and claim nothing it doesn't say.
- `min_words` and `max_words`: 800 and 1,200.

The output is `{feedtext}`, Markdown.

## The checks

- **Length:** 800 to 1,200 words. Link text counts; the `#` marks don't.
- **Keywords:** every trending and supporting keyword appears as written, in the prose or in a link's text.
- **Structure:**
  - Open with a paragraph, not a heading.
  - Use only `##` and `###` headings: no title (CADE adds it) and nothing deeper.
  - No HTML and no code fence.
- **Links:**
  - Link each entry of `links` 2 or 3 times, as `[keyword](url)`, with its `keyword` as the exact anchor text and its exact `url`.
  - Add no other link.
  - When `links` is empty (`clustered_keywords`), the text has no links at all.

## How to write it

- An opening paragraph of 80 to 100 words that introduces how the group's topics connect. Put each trending keyword in the first 200 words where it reads naturally.
- Three or four `##` sections, 180 to 250 words each, built from `questions`. Turn the questions into statement or thematic headings ("Why is X important?" becomes "## Why X matters"), with `###` only for a deeper point.
- Draw on every outline's sections and merge the themes they share. Leave out comparison tables and media.
- A synthesis section that shows how the topics fit together, then a short closing paragraph of 50 to 70 words.
- Spread the links over different sections rather than bunching them.
- Write in `site.language` and keep to the site's rules: nothing from `topics_to_avoid`, `claims_to_avoid` or `phrases_to_avoid`, and only claims `site.facts` and the outlines support. No word counts in headings.
