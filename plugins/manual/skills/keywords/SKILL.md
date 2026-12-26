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

## A find keywords job

A find keywords job (`find_keywords`) proposes keywords for a domain's keyword list in onboarding step 4. After the list is confirmed, a migrated domain in the new order goes on to the funnel plan, then publishing and a crawl, then the topical map; every other domain builds the map first. Read which with `api_get("/domains/{domain}/onboarding")`: a `keywords` step in `steps` means the new order. Never guess it. `jobs_start` opens one on any domain, and it waits for you at `proposal`, its one stage. Nothing is gathered before you claim it: you research the domain with your tools, then write the proposal.

`context` holds the packet:
- `asked_for`: how many keywords the job looks for, at most;
- `list`: the keywords already in the list, each with `keyword` and `page` (the address of the page it names, or null);
- `named_pages`: the pages a person named that have no keyword yet, each with `url`, `title`, `headings` and `searches`;
- `services`: the site profile's services, each with `name` and `covered` (a keyword of the list holds the name);
- `areas`: the areas the business serves, ranked, each with `name` and `source`;
- `site_searches`: Search Console queries the site appeared for, each with `query` and `impressions`;
- `competitors`: the hosts of the similar businesses the site profile stores;
- `instructions`: the rules of a proposal. Read them and follow them; this skill does not repeat them.

The packet holds stored data only. Research before you write, in this order:
1. Read `competitors`.
2. Find similar businesses with `keyword_serp`, at most 2 lookups, on the main services at the business's first area. Read the organic results that are similar businesses with `serp_page`.
3. Find suggestions with `keyword_suggest` on up to 10 services.
4. When the packet is not enough, read further with `keyword_list`, `search_console_queries` and `site_pages`.
5. `keyword_check` a phrase you are unsure of, one phrase at a time.

Fill the count in the order `instructions` gives: a keyword for each named page, then each uncovered service a customer would search for, then the services in each area, and buyer-stage questions only while the count has room. Two instructions decide most findings: one keyword per named page, with `page` set on that keyword alone, and every keyword written as a customer would search it, in lower case. Fewer than `asked_for` is fine when the material holds no more good ones.

Write at most `asked_for` keywords, each `{keyword, source, backed_by, page}`:
- `keyword`: the search, in lower case.
- `source`: `services`, `site_searches`, `page_searches`, `similar_businesses` or `search_suggestions`.
- `backed_by`: what backs the source:
  - `services`: a service's `name`; `site_searches`: a `query`; `page_searches`: a `query` from that named page's `searches` (set `page` to the page's `url`);
  - `similar_businesses`: the address of the similar business's site you read with `serp_page`, never the domain's own;
  - `search_suggestions`: the suggestion exactly as `keyword_suggest` gave it.
- `page`: the named page's `url`, on the one keyword proposed for that page; otherwise leave it out.

Leave `searched_for` and `search_count` out. `searched_for` is CADE's: it sets it from Search Console's count, else `yes` when one of your `search_suggestions` keywords names the phrase, else `unknown`. Leave `chat_approval` and `approval` out too.

The checks refuse:
- more keywords than `asked_for`;
- a keyword already in `list`;
- the same keyword twice;
- a `backed_by` that does not fit its `source` (a service, query or page the packet does not hold; a `similar_businesses` site that is the domain's own; a `search_suggestions` entry with no suggestion), or a `page_searches` keyword with no `page`;
- a `page` that is not in `named_pages`, or a second keyword for one page;
- a named page left without a keyword while another keyword comes first;
- a business or brand name (the domain's own, a `competitors` host, or a site named by a `similar_businesses` keyword);
- an avoided topic;
- a keyword the fit check says the business can't write about;
- (the last check sets `searched_for` and never refuses).

You do not approve this stage. After you submit and it passes, the person keeps or removes keywords in onboarding step 4; confirming the list, or starting a new find, closes the review. When the proposal holds no keyword, the job ends. `jobs_start` takes no options; it skips with `not_on_platform`, `keyword_list_locked`, `keyword_list_full`, `profile_not_confirmed`, `search_console_not_ready`, `platform_unreachable` or `open_job`, and a skip makes no job.

## New keywords after the funnel plan

A domain with an approved funnel plan gets pages for new keywords by extending the plan, in this order. No tool here reopens or confirms a list.

1. A person reopens a list locked under the map: "Reopen list" in onboarding step 4. It is refused while a map is being built or revised or a funnel plan job is open, and while the list holds more keywords than the package allows.
2. The new keywords are added. A person types or uploads them in step 4. On a migrated domain whose old package keywords are missing, `package_keywords_import(domain)` previews the import: show it, and only on a yes for that domain send it with `dry_run=false` and `confirm_domain`. A locked list takes none until it is reopened.
3. A person confirms the list.
4. After the operator's yes, `jobs_start("funnel_plan", [domain], 1, extend=True)`; work it as `manual:funnel-plan` says.

The plan's rows and pages stay as they are throughout.
