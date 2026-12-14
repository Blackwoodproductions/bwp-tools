# What a fix touches, check by check

One row for every rubric check in the packet: who can fix it, how, what the change can set off, and when it needs a person. The packet carries the rubric, its evidence and the never-recommended list; this file holds the how, which the packet does not. Use it at `checks` to know what a verdict leads to, at `plan` to pick the `field` and `group`, and at `fixes` to make the change.

| Who | Means |
|---|---|
| **Site** | You, with a WordPress write, as a `site` item. The write mechanics are `manage`'s, and a title or description is `seo-fields`'s |
| **Person** | A person in Google's profile editor, as a `compliance` or `profile` item. You write the steps; you change nothing |
| **Neither** | Report only: no item, or a line in `needs_person` |

A profile change is made by a person signed in as an owner or manager of the profile, except a chosen item the fixes packet marks `assistant_writes`, which you write with `profile_write`. Edits to a name, address, category or hours can put the profile back in review ("pending edits") or ask for verification again. Say so in each profile item's steps, and tell the person to change categories on their own, never in the same sitting as a name or address edit.

## Compliance

Reported first: a suspended profile ranks for nothing. All are the person's, in Google. None has a site fix.

| Check | Who | How | What it can trigger | Needs a person when |
|---|---|---|---|---|
| `address_not_real` | Person | Edit profile, Contact, Business location. A PO box, mail store or virtual office is not eligible: the person uses a real address, or hides it if they serve customers at theirs | Re-verification, a possible hold | Always. The `address` item needs a `trade_off` |
| `name_has_extra_words` | Person | Edit profile, Business name, set to the real-world name used on the signage and everywhere else. Propose the registered name only; never add words | A name change goes to review | Always. The `name` item needs a `trade_off`: the practitioner finding says keywords in a name rank, Google's rule forbids them |
| `shared_phone_or_address` | Person | A second profile in the same category at one address is filtered. Choose which one stays, then change the other's category or contact details | Possible filtering of both | Always. Also `needs_person` when it needs the other business's owner |
| `website_forwards` | Person | Edit profile, Contact, Website: the address of the page that answers on the business's own domain, not one that forwards. The `website_url` item | Nothing known | Always. When the redirect is the site's own (a page or host of this domain forwarding elsewhere), add a `needs_person` line naming it and where it is set: no `site` field covers redirects. The site side is `profile_links_page` |
| `sab_shows_address` | Person | A service-area business that serves nobody at its address hides it: Edit profile, Contact, Business location, "I deliver goods and services to my customers". `address_shown` item | Rankings near the address can drop | Always. The `trade_off` says hiding costs rankings. Never propose showing an unstaffed address |
| `review_burst` | Neither | No action is proposed. Say what the snapshot shows (many reviews in a short span) and that reviews should arrive as customers leave them | Nothing | Always: report only |
| `marked_closed` | Person | Edit profile, Hours, Mark as open, or reopen with the opening date. `open_status` item | Possible re-verification | Always. Confirm the business really is open before an item |
| `live_differs` | Person | The live listing differs from the owner's version (an edit by Google or a stranger, listed in `profile.live_differs` when known). The person reviews it in the profile and accepts or reverts it | A pending edit | Always |

## Ranking

| Check | Who | How | What it can trigger | Needs a person when |
|---|---|---|---|---|
| `primary_category` | Person | Edit profile, Business category, the most specific one the rivals in the pack use. `primary_category` item. Say which category the rivals have | A wrong change can drop rankings quickly (a test showed a fall from 1 to 31 overnight); the change alone, never with a name or address edit | Always |
| `additional_categories` | Person | Edit profile, Business category, Add another category: the ones the rivals use that fit. Unrelated ones hurt | Possible re-verification | Always. Not a ranking dilution: 500 audits found none |
| `hours` | Person | Edit profile, Hours: the hours a customer is really served. `hours` item | Nothing, but hours shown must be true | Always. Needs a `trade_off`: 24-hour listings rank and convert better, but hours nobody serves are forbidden. Name the compliant route, such as an answering service that takes the job |
| `rating` | Neither | A low rating is not a field to change. Report the rating and how the rivals compare; ask for reviews from real customers | Nothing | Always: report only. No threshold is claimed |
| `review_count` | Neither | Fewer than 10 reviews is the finding. Ask real customers for reviews through the profile's review link, with no reward and no selecting who is asked | Nothing | Always: report only |
| `review_recency` | Neither | Reviews arrive as customers leave them; a profile with none this month is the finding. Same ask as `review_count` | Nothing | Always: report only |
| `reviews_with_text` | Neither | Ask customers to say what the job was, not for stars alone. No threshold | Nothing | Always: report only |
| `services` | Person | Edit profile, Services: add the predefined services the category offers and the ones the website lists. `services` item | Nothing | Always. Name the services from the site's own pages |
| `map_pin` | Person | Edit profile, Contact, Business location, drag the pin to the entrance. `map_pin` item | Possible re-verification | Always |
| `address_showing` | Neither | Informational only. State what hiding the address costs, and that showing one nobody staffs is not allowed | Nothing | Always: no item |
| `verified` | Person | Verification from the profile, by the method Google offers (postcard, phone, video). `verification` item | The profile shows only once verified | Always |
| `completeness` | Person | Edit profile: fill the attributes and fields the category offers, in the sections Google lists. `attributes` item | Nothing | Always. Only attributes that are true |

## Landing page

The site side: the only checks a write can fix. The landing page is the one `profile.website` points at. Read it with `context=edit`, change the least that fixes the finding, and keep everything else.

| Check | Who | How | What it can trigger | Needs a person when |
|---|---|---|---|---|
| `nap_matches` | Site | The page's name, address and phone match the profile exactly. Find where each lives (page body, footer widget, theme option, header) and change it there with the `manage` routes: `page_name`, `page_address`, `page_phone` items. Read the page back | Nothing | The value is in a theme file, a page builder widget the route cannot reach (Elementor: `manage`'s Elementor routes change a widget's text), or the footer is the theme's. If the profile is the one that is wrong, the fix is a profile item |
| `title_and_headings` | Site | Title and main heading carry the service and the city. The title and description through `seo-fields` (`seo_title`, `seo_description`: 30 to 60 and 70 to 160 characters); the heading in the page content (`heading`). Write from the page's own text, no stuffing | Nothing | The theme prints the title, or no SEO plugin is installed (`no_seo_plugin`, `several_seo_plugins`, `seo_plugin_not_set_up`) |
| `service_pages` | Neither | Google cannot rank a profile for a service the site does not show. A missing service page is the person's to write; list it in `needs_person` with the service and the city. Offer a draft only when asked | Nothing | Always: no `site` field creates a page |
| `local_business_schema` | Site, in part | LocalBusiness structured data with the name, address, phone, hours and `sameAs`, taken from the profile. On a site whose SEO plugin has a local business setting, that is a `seo-fields` settings write. Otherwise a Custom HTML block in the page content, `local_business_schema` item, and read it back from the page to see the script survived | Nothing | WordPress strips the script from content for the connection's user, or the plugin keeps no such setting: `needs_person` with the JSON-LD text to paste |
| `profile_links_page` | Person | The profile's website points at the page that matches the profile (the location's page, not a generic home). `website_url` item; the person changes the link in Google | Nothing | Always on the profile side. If the matching page does not exist, as `service_pages` |
| `map_embed` | Site | Low priority. An embed of the profile's Maps address on the contact page: a Custom HTML block or the page builder's map widget, `map_embed` item, read back | Nothing | The block is stripped from content, or the page is built with a theme template the route cannot reach |

## Conversion

Rated low for ranking and high for conversion: never call these ranking work. All are the person's, in Google.

| Check | Who | How | What it can trigger | Needs a person when |
|---|---|---|---|---|
| `review_replies` | Person | Reply to each review, individually and in the owner's own words; templated replies put off half of readers. `review_replies` item. No keywords in replies | Nothing | Always |
| `review_standing` | Neither | Fewer than 20 reviews, or under 4.5, or none in three months, changes who calls. Report it as `rating`, `review_count` and `review_recency` do | Nothing | Always: report only |
| `photos` | Person | Edit profile, Photos: real photos of the premises, team and work, with no geotagging. `photos` item | Nothing | Always |
| `booking_url` | Person | Edit profile, Contact, Booking or appointment link, to the site's booking page. `booking_url` item | Nothing | Always. If the site has no booking page, `needs_person` |
| `description` | Person | Edit profile, Business description: what the business does and where, in plain words, with no links, prices or keyword lists. `description` item | Nothing | Always |
| `posts_qa_social` | Neither | Useful space on the profile, not a ranking lever. Do not propose posting often "for ranking". Mention the Q&A and posts only as a conversion note when the profile has none | Nothing | Always: no item |

## Never an item

These are what the audit never proposes, so the plan has no way to say them: geotagging photos, keywords in review replies, the description or posts, service-area lists as ranking work, posting more often for ranking, review incentives, review gating. CADE refuses an item whose `field` is one of them, or a `name` item that adds a word to the name, or an `address_shown` item that shows the address.
