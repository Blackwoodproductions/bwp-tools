---
name: faq
description: Write the answers stage of a CADE manual-mode FAQ job - answer the job's question from its published article, in the business's own voice, or mark it unanswerable - so it passes CADE's checks in the first round. Use when a claimed job's open stage is answers, or for "answer the FAQ for job {id}", "fix the FAQ findings", "why was this answer refused". Claiming and submitting are manual:work-jobs; starting FAQ jobs is jobs_start there.
---

# manual: faq

A FAQ job answers one question that a published article raised. You write the `answers` stage; CADE's `publish` stage then publishes the answer, or records the question as unanswerable and publishes nothing.

The packet's `context`:
- `questions`: the question with its `question_id`. It is often a raw keyword phrase.
- `article`: the article it belongs to (`keyword`, `title`, `description`, `url`, `markdown`).
- `site`: the business's facts and rules.

If `questions` is empty, the article or the question is gone: release the job and report it.

## The output

One entry per packet question: `{question_id, question, answerable, answer}`.

- `question_id`: copied from the packet.
- `question`: the question as the FAQ will show it. Rewrite a raw phrase into a complete question in sentence case that ends with "?": "affordable seo services for startups" becomes "What are affordable SEO services for startups?".
- `answerable`: false when neither the article nor `site.facts` holds the answer. Then leave `answer` out: an unanswerable question with an answer is refused. Don't stretch the article to cover a question it doesn't answer.
- `answer`: 100 to 350 words of Markdown; aim for 100 to 250.

## How to answer

- **Speak as the business.** Use `site.point_of_view` (`first_plural` "we/our", `first_singular` "I/my", `third_person`), "we" when it is absent, and address the reader as "you". Never name the business in the third person under "we". Match `site.writing_tone`.
- **Open with the answer.** The first sentence answers what was asked. Never open with "Based on the provided content", "This article", "Here are the key points" or a restatement of the question: CADE refuses a meta-preamble, and the reader never sees the article you worked from.
- **State only what the article and `site.facts` support**, and never say where a fact came from.
- **Keep to the site's rules.** Never mention anything in `topics_to_avoid`, `claims_to_avoid`, `phrases_to_avoid` or the services the business doesn't offer. Keep geography inside the business's location. Add `required_disclaimers` where they fit.
- **Don't refuse in an answer.** "I'm unable to answer…" or "We don't have information…" reads as a refusal and is refused. Mark the question unanswerable instead.
- **Markdown:** `**bold**` for key terms, a blank line between paragraphs, and each list item on its own line with a blank line between items. No HTML, no `***`, no headings.
