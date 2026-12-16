---
name: site-profile
description: Write the six agent stages of a CADE manual-mode site profile job (task type categorization) - location, business_profile, categories, services, brand_voice, compliance - from the site's own crawled pages, using the cade-mcp tools site_page, site_search and category_search, so each stage passes CADE's checks; then walk the operator through validating the profile. Use when a claimed job's open stage is one of those six, or for "write the site profile for {domain}", "fix the location findings", "why was this category refused", "validate the profile for {domain}". Claiming and submitting are manual:work-jobs.
---

# manual: site-profile

The site profile is what every other job on the domain writes from: its facts, its voice, its rules. Until a person validates it, no other job on the domain can be claimed, so CADE hands out site profile jobs first. The job has six agent stages, then `profile`, where CADE assembles them for a person to approve.

**Every stage** works from the site itself:
- `context.important_pages` lists the site's top pages (`page_id`, `url`, `title`). Read them with `site_page(domain, page_id)`, and find others with `site_search(domain, q)`.
- Take every fact from a page. Never fill a field from what businesses like this one usually do.
- `context.rules` lists what this stage's checks hold you to.
- A fact is `{value, confidence}`. Use 0.9 to 1.0 when a page states it plainly, and 0.7 to 0.89 when a page clearly implies it. CADE doesn't store a fact under 0.7, so leave `value` null rather than guess.
- When the site has no crawled pages, the checks can't compare against it and your values stand. Be stricter, not looser.

## location

- `language_code` is `xx-YY` (`en-US`), and `iso_language` is its first half (`en`).
- `country_code` is the country the business operates in, not the one its domain suggests.
- `subdivision_code` lies in that country (`US-CA`, `CA-BC`).
- `city` and `zipcode` are the ones the site shows. A city no page names is refused. A postal code the site doesn't show earns "No page shows X; the site gives Y": use Y.

## business_profile

- `business_model` is a `key` from `context.business_models`.
- `description` is 250 to 400 words of flowing prose in `context.language`.
- `primary_keyword` is 1 to 3 lowercase words.
- `competitors` lists 5 to 20 bare hostnames of businesses that sell the same services in the same market. Find them with your own web search on the primary keyword and the city. A directory, a marketplace or a hostname you haven't seen in a result doesn't count.
- Contact facts (`business_name`, `business_address`, `phone_number`, `email`, `year_established`) are the ones a page shows. The checks compare phone and email with the site and look for the others on a page. "Empty, but the site gives Y" means a page has it: fill it in.

## categories

Search the taxonomy with `category_search(q)`, 3 to 5 short queries about what the business sells ("emergency plumbing", "drain cleaning"). Pick 1 to 3 paths from what it returns, best first, each once, copied exactly. Give each a `confidence_score`. A path the search can't return is refused.

## services

- Each entry in `services_offered`, `service_areas` and `licenses_certifications` is one a page supports. Word it the way the site does.
- `services_not_offered` only when a page says the business doesn't do it.
- A finding "No page supports '…'" means drop it, or quote the site's own wording.
- `service_prices` is optional: a list of `{service, low, high, unit, currency, note}`. Each `service` is one of the `services_offered` in the same submit (case ignored), with at most one price per service. `unit` is `per_job`, `per_hour` or `from`; a `from` price has no `high`, and any other `high` is never below `low`. `currency` is three capitals (`USD`). `note` is optional, 200 characters at most.
- Give a price only when a page states it, with that page's address. Leave the rest out. Each price carries the address of the page that states it, as the other found fields carry their source.
- CADE answers a finding on `service_prices.value[i]` for a price no stored page shows. A job claimed before this release may leave the field out.

## brand_voice

- `key_phrases` are 3 to 8 phrases quoted word for word from a page. A phrase no page says is refused.
- `writing_tone` is one of professional, friendly, casual, formal, authoritative, conversational. `point_of_view` is `first_plural`, `first_singular` or `third_person`.
- `phrases_to_avoid` only when the site states such a rule.

## compliance

- `topics_to_avoid`, `claims_to_avoid` and `required_disclaimers` keep future articles out of trouble. Fill them from the business's field and what the site says.
- When the business itself practises healthcare, finance or law, `claims_to_avoid` and `required_disclaimers` carry that industry's entries from `context.regulated_industry_rules`, as written, at a confidence of 0.7 or more.
- `resource_sites` are authoritative sites in the field (a regulator, a professional body), each a base URL ending in `/`.

## Validating the profile

After `compliance`, CADE assembles the stages into `profile`. That stage never auto-approves: the job goes `in_review` and your lease ends.

1. Read the job back with `api_get /jobs/{job_id}` and show the operator the profile stage by stage.
2. Point out what is uncertain: values left null, confidences under 0.7, and findings a person must decide.
3. A person approves it in CADE's review (`PUT /jobs/{job_id}/stages/profile/approval`). Admins can send that with `api_write`, but only on the operator's explicit yes.

Approval validates the site profile. The domain's other jobs become claimable, and CADE opens a keyword discovery job.
