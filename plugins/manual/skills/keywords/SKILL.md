---
name: keywords
description: Choose high-intent keywords for a CADE domain the way CADE's discovery does, with the cade-mcp tools keyword_candidates, keyword_suggest, keyword_serp, serp_page and keyword_check. Use for an article job's keyword stage with no fixed keyword, and for "plan keywords for {domain}", "what should {domain} write about next", "is {phrase} a good keyword for {domain}", "check {phrase} for {domain}". Reads only; nothing is stored for the domain outside a job.
---

# manual: keywords

All five tools read one domain's data. Two of them spend DataForSEO money:

| Tool | Cost |
|---|---|
| `keyword_candidates(domain, limit)` | Free |
| `keyword_suggest(domain, q, questions)` | Free; cached 30 days |
| `keyword_check(domain, keyword)` | A few small LLM calls |
| `keyword_serp(domain, keyword)` | One paid DataForSEO lookup per keyword every 30 days; repeats come from the cache |
| `serp_page(domain, keyword, rank)` | A direct fetch first, a paid parse when that gives too little |

`keyword_serp` and `serp_page` share a limit of 10 calls a minute per operator. On a 429, wait the seconds CADE names.

## The method

1. **Candidates.** Start from `keyword_candidates`. Prefer `source: gap` (a real search question that deserves its own page), then topics two or more peers publish (`n_peers`), then topics with `demand`. In a job, `context.keyword_candidates` adds the domain's unused pool keywords.
2. **Intent.** Keep service and buyer-question topics: cost, process, eligibility, choosing, comparing. Drop definitions, trivia, and services the business doesn't offer (`context.site.facts`).
3. **Phrasing.** Phrase the topic as a customer would type it. Add the city only when the business is local and the search is local.
4. **Demand.** Test a new phrase with `keyword_suggest`. If no suggestion shares most of its words, nobody searches it: drop it or rephrase it.
5. **The results page.** Read `keyword_serp` before you commit. Plan to answer the questions the top results leave open; `people_also_ask` and `related_searches` feed the article's questions. Send a question that deserves its own page to `questions_for_later`. Read a top page with `serp_page` only when its title doesn't tell you enough.
6. **Check.** Run `keyword_check` on the final phrase and on each supporting keyword. `usable: false` lists the findings (a topic the site avoids, a near-duplicate of a past article): pick another phrase. One call now is cheaper than a round of findings later.

## Planning for a domain

For "plan keywords for {domain}", follow steps 1 to 6 for 5 to 10 topics and give one table: `keyword | intent | source | why | check`. Nothing is stored for the domain.
