# What a fix touches, check by check

For every check the audit runs: where its fix lives on a WordPress site, and whether a write through `wp/v2` can make
it. Sort each finding with this table before you plan.

| Mark | Means |
|---|---|
| **yes** | A write to a page, post, menu item or widget makes the fix on any WordPress site |
| **yoast** | Only on a site running Yoast SEO, through the page's `meta` (below). Any other SEO plugin, or none: needs a person |
| **part** | Some cases are fixable (named in the row); the rest need a person |
| **no** | Needs a person: the server, the theme, robots.txt, redirects, the sitemap plugin, or the firewall |
| **ask** | Advisory: left out of the score. Fix only when the person asks for it by name |

## SEO plugin fields

Titles, descriptions, canonicals and noindex belong to the site's SEO plugin. Change them with the `seo-fields`
skill: `seo-toolkit/seo-fields/{id}` reads and writes them in one shape for Yoast SEO, Rank Math and All in One SEO,
through the SEO plugin's own code. Its write takes `audit_fix` like any other:

```
api_write("POST", "{wp}/seo-toolkit/seo-fields/{id}", confirm_path="{wp}/seo-toolkit/seo-fields/{id}",
          body={"confirm_route": "seo-toolkit/seo-fields/{id}",
                "body": {"version": "{version}", "fields": {"description": "..."}},
                "audit_fix": {"check_id": "...", "page_url": "...", "summary": "..."}})
```

- **Which plugin.** `api_get("{wp}/seo-toolkit/seo-fields")` names it. Its refusals `no_seo_plugin`,
  `several_seo_plugins` and `seo_plugin_not_set_up` put every field finding under "needs a person", with that reason.
- **Read back from `effective`**, not `stored`: it is what the page prints. Yoast SEO and Rank Math print no canonical
  on a noindexed page.
- **Older plugin (`PLUGIN_ROUTE_MISSING`).** Update the plugin as `manage` says. Until then only Yoast SEO can be
  written, through the page's `meta`: `_yoast_wpseo_title`, `_yoast_wpseo_metadesc`, `_yoast_wpseo_canonical`,
  `_yoast_wpseo_meta-robots-noindex` (`"1"` noindex, `"0"` index, `""` the site default), as
  `{"meta": {"_yoast_wpseo_metadesc": "..."}}`, read back with `context=edit`. Rank Math answers 200 to such a write
  and saves nothing; All in One SEO keeps its fields in its own table. Both need the updated plugin.
- **No SEO plugin.** WordPress prints the post `title` and the site name, and prints no meta description at all, so
  description findings need an SEO plugin installed by a person.

## Finding the WordPress item behind a URL

1. The homepage: `settings` gives `show_on_front`; when it is `page`, `page_on_front` is the page id.
2. Any other URL: take the last path segment as the slug and read `pages` with `{"slug": "...", "_fields": "id,link,status"}`,
   then `posts`. Keep the item whose `link` is the URL (any form: `www.` or bare, trailing slash or not), and note
   whether it is a page or a post: the write goes to `pages/{id}` or `posts/{id}` to match.
   For 1.01, a missing page may be a draft or in the trash, which a plain read leaves out: read again with
   `{"slug": "...", "status": "draft,pending,private,future,trash", "context": "edit", "_fields": "id,link,status,title"}`
   and match the slug and title before offering to publish it.
3. No match: the URL is an archive, a category or tag page, or a plugin's page. Its title and content come from the
   theme or that plugin: needs a person.

A post whose `meta` holds a filled `cadeID` is an article the service published. Every post on a site with the plugin has the key; an empty one (`""`) is an ordinary post. Do not edit it through the WordPress route:
the service rewrites it on its next update. List it as needing a person.

## Crawling, indexing and status

Before a fix for 1.04, 1.06 to 1.08 or 1.13, find the source with the `indexing-blockers` skill: it names the
plugin, theme or setting behind a noindex, a header or a block, and tells a real block from a fake-Googlebot one.

| Check | Fix touches | Mark |
|---|---|---|
| 1.01 Page status | the page, or a redirect | part: a page left in draft or in the trash can be published again (`status: publish`, after a yes); a redirect needs a person |
| 1.02 robots.txt reachable | the server | no |
| 1.03 robots.txt valid | robots.txt | no |
| 1.04 Important URLs not blocked | robots.txt | no |
| 1.05 CSS and JavaScript not blocked | robots.txt | no |
| 1.06 Unwanted `noindex` | the page's robots meta | yoast: `_yoast_wpseo_meta-robots-noindex` to `"0"`. A noindex on every page is usually Settings > Reading > "Discourage search engines": a `settings` write of `{"blog_public": 1}` when the settings read lists `blog_public`, else a person |
| 1.07 `noindex` hidden by robots.txt | robots.txt | no |
| 1.08 Directive conflicts | robots meta, headers, robots.txt | part: yoast for the page's own noindex; the rest no |
| 1.09 Viewport tag | the theme | no |
| 1.10 Character set | the theme | no |
| 1.11 Server errors | the server | no |
| 1.12 Dead URLs still listed | the sitemap plugin, or the page | part: as 1.01 when the page should be back |
| 1.13 Search-bot access | the firewall or security plugin | no |
| 1.14 HTTPS | the server | no |
| 1.15 Mixed content | addresses in content, theme or plugins | part: an `http://` address inside a page's content (images, links) can become `https://` |
| 1.16 Redirect chains | redirects, and links that point at them | part: links in content and menu items can point straight at the final URL; the redirects need a person |
| 1.17 Temporary redirect used as permanent | redirects | no |
| 1.18 Redirect to a non-canonical URL | redirects | no |
| 1.19 Redirect loops | redirects | no |
| 1.20 Soft 404 by pattern | the theme or server | no |
| 1.21 Crawl depth | links to the page | yes: a link from a related higher page, or a menu item |
| 1.22 Oversized page | theme and plugins | no |
| 1.23 Crawl waste | internal links and the sitemap | part: links in content and menus |
| 1.24 Soft 404 by content | the page | ask |
| 1.25 Indexable text | the page's content | ask |

## URL structure and canonicals

| Check | Fix touches | Mark |
|---|---|---|
| 2.01 Readable URLs | the slug, and a redirect | no: a new slug needs a redirect from the old address first |
| 2.02 Hyphens between words | the slug | no |
| 2.03 Fragments that change content | the theme | no |
| 2.04 Parameter format and encoding | the theme or plugins | no |
| 2.05 Letter case | redirects | no |
| 2.06 Session ids in URLs | the server or plugin | no |
| 2.07 Faceted navigation | robots.txt, the shop plugin | no |
| 2.08 Tracking parameters in internal links | links in content and menus | yes |
| 2.09 Trailing slash | redirects, internal links | part: links in content and menus can use the page's own form |
| 2.10 Canonical present | the theme or SEO plugin | no |
| 2.11 Canonical target valid | the page's canonical | yoast: set `_yoast_wpseo_canonical` to a live address, or empty it |
| 2.12 Self-referencing canonical | the page's canonical | yoast: empty `_yoast_wpseo_canonical` unless the page really is a copy |
| 2.13 Canonical chains | the page's canonical | yoast |
| 2.14 www and bare host | redirects | no |
| 2.15 HTTP and HTTPS copies | redirects | no |
| 2.16 Canonical placement | theme and plugins | no |
| 2.17 Sitemap agrees with canonicals | the sitemap plugin | no |
| 2.18 Conflicting signals | canonical, redirects, sitemap, links | part: yoast canonical and internal links; redirects and sitemap no |

## Sitemaps

3.01 to 3.12 (sitemap exists, named in robots.txt, valid XML, size limits, only indexable URLs, important pages listed,
`lastmod`, image, video and news sitemaps, index file, URL form): **no**. The sitemap comes from WordPress core or the
SEO plugin, and its settings are not open through `wp/v2`. 3.05 and 3.06 change by themselves when a page's noindex
changes (Yoast leaves noindex pages out).

## On-page content

| Check | Fix touches | Mark |
|---|---|---|
| 4.01 Title present | the `<title>` | yes: the post `title`; on Yoast, `_yoast_wpseo_title` too |
| 4.02 Duplicate titles | the `<title>` | yes, as 4.01 |
| 4.03 Title length | the `<title>` | yes, as 4.01. The post title is usually also the page's main heading: on Yoast prefer `_yoast_wpseo_title` |
| 4.04 Boilerplate titles | the `<title>` | yes, as 4.03 |
| 4.05 Default titles | the `<title>` | yes, as 4.03 |
| 4.06 Title quality | the `<title>` | ask |
| 4.07 Title matches content | the `<title>` | ask |
| 4.08 Title language and brand | the `<title>` | ask |
| 4.09 Description present | the meta description | yoast: `_yoast_wpseo_metadesc` |
| 4.10 Duplicate descriptions | the meta description | yoast |
| 4.11 Description length | the meta description | yoast |
| 4.12 Description quality | the meta description | ask |
| 4.13 Main heading present | the page's H1 | part: when the theme prints no title, add one heading block at the top of the content; otherwise the theme |
| 4.14 Several H1s | headings in content or the theme | part: an extra H1 inside the content becomes an H2; an H1 the theme prints (the page title, a logo) needs a person |
| 4.15 Heading order | headings in content | yes: fix the levels in the content |
| 4.16 Headings describe the sections | headings | ask |
| 4.17 Thin page | the page's text | no: the text is the person's to write. Offer a draft only when asked |
| 4.18 Near-duplicate pages | two pages | no: merging is the person's call; a yoast canonical can point one at the other after their yes |
| 4.19 Publication date | the theme, structured data | no |
| 4.20 Snippet controls | the page's robots meta | no: Yoast keeps it in `_yoast_wpseo_meta-robots-adv`, not tested |
| 4.21 Keyword stuffing | the page's text | ask |
| 4.22 Meets the search intent | the page's text | ask |
| 4.23 Freshness | the page's text | ask |
| 4.25 Answer-ready structure | the page's text | ask |

## Internal links

| Check | Fix touches | Mark |
|---|---|---|
| 8.01 Non-crawlable links | links in content, menus, theme | part: a link in the content becomes `<a href="...">`; the theme's no |
| 8.02 Empty anchor text | links in content | yes: give the link words, or its image an `alt` in the content |
| 8.03 Orphan pages | links to the page | yes: a link from a related page, a listing page or the menu |
| 8.04 Broken internal links | links in content and menus | yes: correct the address, or remove the link. Links in the footer or header may be the theme's |
| 8.05 Depth of important pages | links to the page | yes, as 8.03 |
| 8.09 Paid links | links in content | yes: add `rel="sponsored"` |
| 8.10 Outbound link health | links in content | yes: fix or remove the dead link; drop `nofollow` from links to the site's own pages |
| 8.12 Breadcrumbs | the theme or SEO plugin | no |

A link that is in no page's content and no menu item lives in the theme, a widget or a template part: `widgets`,
`template-parts` and `templates` hold the last two on block themes.
