---
name: keywords
description: Choose high-intent keywords for a CADE domain the way CADE's discovery does, with the cade-mcp tools keyword_candidates, keyword_suggest, keyword_serp, serp_page and keyword_check, and write a keyword discovery job's peers and keywords stages. Use for an article job's keyword stage with no fixed keyword, a claimed keyword_discovery job, and for "plan keywords for {domain}", "what should {domain} write about next", "is {phrase} a good keyword for {domain}", "check {phrase} for {domain}", "judge the peers for job {id}". Outside a job it reads only; nothing is stored for the domain.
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

## A keyword discovery job

A keyword discovery job refills a domain's topic candidates from what its peers publish. CADE opens one when the site profile is validated, when the domain runs low on candidates, or on `jobs_start`. Before the job waits for you, CADE gathers the material: candidate sites, each one's home page, and up to 25 article outlines (`title | headings`) per site. You judge the peers, then name the topics. After `keywords` is approved, CADE stores the topics, and `keyword_candidates` lists them.

### peers

`context.sites` lists the candidates, each with its `url` and its `home` page extract (`(unreachable)` when CADE couldn't read it). Give every site exactly one verdict, `{url, is_peer, reason}`:
- `url`: copied as the packet lists it.
- `is_peer`: true for a business that sells services like this one's directly to customers, in any location.
- `reason`: at most eight words.

Not peers: directories and marketplaces, manufacturers and suppliers, software vendors, media and news, universities, hospitals and government, associations. When the extract is too thin to judge, read the site yourself if you can; otherwise it is not a peer.

### keywords

`context.articles` holds each approved peer's outlines, `context.written_keywords` what the domain already has, and `context.city` its city. Write at most 60 keywords, each `{keyword, kind, covered_by}`:
- **One per customer topic.** One keyword per distinct customer topic the peers cover; merge the same topic across peers. Skip company news, hiring, events, promotions and location or service-area pages.
- **The phrase.** As a customer would type it: lowercase, no business or brand names. Add `city` only when the business is local and the search is local.
- **`kind`.** `service` or `buyer_question` (cost, process, recovery, eligibility, choosing, comparing). Leave out definitions, trivia and services the business doesn't offer (`context.site.facts`).
- **`covered_by`.** The approved peers whose outlines cover the topic, as listed in `context.peers`.
- **Your own topic.** A topic from your own research has an empty `covered_by`. Test it with `keyword_suggest` first: with neither peers nor demand it ranks last.
- **Leave out** a topic `written_keywords` already answers and the site's `topics_to_avoid`. Leave `demand` out: CADE sets it.

The checks refuse:
- a business or brand name (the domain's own, or a candidate site's name spelled across words);
- a `covered_by` site that isn't an approved peer;
- an avoided topic;
- a near-duplicate of an article the site already has;
- a topic the fit check says the business can't write about.

When you're unsure of a phrase, `keyword_check` runs the avoided-topic, near-duplicate and fit checks on it.
