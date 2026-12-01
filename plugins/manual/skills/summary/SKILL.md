---
name: summary
description: Write the summary stage of a CADE manual-mode summary job - a short plain-prose description of the business framed by one keyword, inside the job's word band - so it passes CADE's checks in the first round. Use when a claimed job's open stage is summary, or for "write the summary for job {id}", "fix the summary findings". Claiming and submitting are manual:work-jobs.
---

# manual: summary

A summary job writes one short description of the business for a syndication feed, framed by one keyword, for a reader who searched that keyword. seo-service asks for it, CADE opens the job, and after your stage CADE stores the text and sends it back to seo-service as written.

The packet's `context`:
- `site`: the business's facts and rules.
- `keyword`: the keyword that frames the summary.
- `min_words` and `max_words`: the word band, 75 to 90 unless the request set another.

The output is `{summary}`.

## The checks

- The word count is inside the band. Count before you submit.
- Plain prose only: no headings, lists, bold, links or HTML. The text lands on the feed as it is.

## How to write it

- **Facts.** Use only what `site.facts` states. Never invent services, credentials, awards, years in business, staff counts, prices or guarantees.
- **No competitors.** Never name one, compare against one, or allude to them ("unlike other shops").
- **The site's rules.** Never mention anything in `topics_to_avoid`, `claims_to_avoid`, `phrases_to_avoid` or the services the business doesn't offer. Follow its pricing approach. Add `required_disclaimers` where they are relevant.
- **Geography.** A national or international business is never described as serving one city. Name a city or region only when the facts state one.
- **The keyword.** Work it in once or twice, naturally, never in two sentences in a row.
- **Voice.** Write in `site.language`, with `site.writing_tone` and `site.point_of_view`. Use `key_phrases` only where they read naturally.
- **The opening.** Start with substance. Never open with "This business…", "The company…", "Summary:" or the domain name. No URL, bare domain or call to action.

If the facts are too thin to reach the band honestly, release the job and say what is missing. Don't pad.
