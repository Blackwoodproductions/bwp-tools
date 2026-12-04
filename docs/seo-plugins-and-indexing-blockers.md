# SEO plugins and indexing blockers

What the `wordpress` skills do with a site's SEO plugin (Yoast SEO, Rank Math or All in One SEO), and how they find
what keeps a site or a page out of Google. The `seo-audit` run ([Audit and fix a WordPress site](audit-and-fix-a-site.md))
uses both; `seo-fields` and `indexing-blockers` can also be asked for on their own.

Both rely on routes of the site's SEO Toolkit plugin (cade-seo 0.19.0 or later), reached through CADE's WordPress
route.

## The SEO plugin

### Which one runs

| The site has | The skills |
|---|---|
| Yoast SEO, Rank Math or All in One SEO, free or paid | Work with it, the same way for all three |
| None of them | Refused (`no_seo_plugin`). WordPress then prints the post title and no meta description; installing an SEO plugin is a person's call |
| More than one active | Refused (`several_seo_plugins`, with their names): both print tags. A person deactivates all but one |
| Rank Math with its setup wizard neither finished nor skipped | Refused (`seo_plugin_not_set_up`): Rank Math prints nothing in that state |

### How a change is made

```mermaid
flowchart LR
    A[Claude shows current and new values] --> B{Your yes}
    B -->|yes| C[CADE WordPress route]
    C --> D[SEO Toolkit plugin route]
    D --> E[The SEO plugin's own save function]
    E --> F[Read back what the page prints]
    B -->|no| G[Nothing written]
```

*One SEO field change. The values go through the SEO plugin's own code, never straight into the database.*

Saving through each plugin's own function keeps its caches and index tables right; a value written behind a plugin's
back "saves" and never shows. Claude reads two things for each page: `stored` (what the SEO plugin holds) and
`effective` (what it prints after its templates), and reports from `effective`, because that is what visitors and
Google get. Every write names the `version` it read, so a change someone made in between is refused
(`stale_version`) rather than overwritten, and every answer carries `previous`, which is the undo.

### Page fields

| Field | Holds | Empty means |
|---|---|---|
| `title` | The SEO title (Claude aims for about 50 to 60 characters) | The plugin's title template builds it |
| `description` | The meta description (about 140 to 160 characters) | The plugin's default, often none |
| `canonical` | The canonical address | The page's own address |
| `robots_index` | `index`, `noindex` or `default` | `default`: the plugin's setting for that post type |
| `social_title`, `social_description` | Open Graph text; Twitter cards show it too | Follow the title and description |
| `focus_keyword` | The plugin's focus keyword | None |

Where each plugin keeps them, for checking in the database or wp-admin:

| Field | Yoast SEO | Rank Math | All in One SEO |
|---|---|---|---|
| `title` | meta `_yoast_wpseo_title` | meta `rank_math_title` | `title` in its `aioseo_posts` table |
| `description` | `_yoast_wpseo_metadesc` | `rank_math_description` | `description` |
| `canonical` | `_yoast_wpseo_canonical` | `rank_math_canonical_url` | `canonical_url` |
| `robots_index` | `_yoast_wpseo_meta-robots-noindex` (`0` default, `1` noindex, `2` index) | `rank_math_robots`, a list | `default` and `noindex` flags |
| `focus_keyword` | `_yoast_wpseo_focuskw` | `rank_math_focus_keyword`, a comma list whose first entry is the focus | `focus_keyword` |
| Saved through | `WPSEO_Meta::set_value` | Rank Math's own sanitizer, then post meta (what its editor does) | `Models\Post::savePost` |

### Site-wide settings

| Setting | Changes |
|---|---|
| `title_template.{type}`, `description_template.{type}` | The title and description template per post type, in the plugin's own variables: Yoast `%%title%% %%sep%% %%sitename%%`, Rank Math `%title% %sep% %sitename%`, All in One SEO `#post_title #separator_sa #site_title` |
| `noindex.{type}` | Takes every page of a post type out of search and the sitemap |
| `noindex.tag`, `.author`, `.date`, `.search`, `.attachment` | Whether those archive pages appear in search |
| `sitemap.enabled`, `sitemap.include.{type}` | The plugin's sitemap, and which post types it lists |
| `separator` | The title separator, one of the plugin's own |
| `organization.name`, `organization.logo` | The Organization in the plugin's schema |

Claude changes at most 10 settings a write. Hiding a post type from search needs its current page count in the
request (`page_counts`), so Claude always says how many pages leave search before you answer. After the last settings
write it clears the whole site's cache once and checks three pages from outside.

### Where the three plugins differ

| | Yoast SEO | Rank Math | All in One SEO |
|---|---|---|---|
| Canonical on a noindexed page | Not printed | Not printed | Printed |
| Robots tag | WordPress prints it from Yoast's choice | Removes WordPress's tag and prints its own | Removes WordPress's tag and prints its own |
| Sitemap turned off | Hands over to WordPress's `/wp-sitemap.xml` | No sitemap at all | No sitemap at all |
| Settings it does not have | `sitemap.include.*` (follows noindex), `noindex.search` (always on) | | |
| Organization logo | On the front page | Only on single pages | On the front page |
| Other | Refreshes what it prints only on a site whose environment type is `production`: on a staging copy a write is stored and the page does not change | After a skipped setup wizard it treats the site as a person, so the organization name prints as a Person | A title equal to its template is stored as empty; the page still prints it. It may hold `#site_title` as the organization name |

All three also drop a noindexed post type from their sitemap, and send Open Graph text to Twitter cards.

### Articles CADE published

An article with a `cadeID` in its meta is rewritten by CADE on its next update, so its body is never edited through
WordPress. Its SEO plugin fields can be changed, since they live outside the body. The site plugin also sets a title
from the article's keyword, and the SEO plugin usually wins: Claude reads `effective` and says which one a visitor
sees.

### A site on an older SEO Toolkit plugin

Before 0.19.0 the SEO routes answer `409 PLUGIN_ROUTE_MISSING`. Until the plugin is updated, only Yoast SEO fields can
be written, through the page's meta keys above. Rank Math answers 200 to such a write and saves nothing, and All in
One SEO keeps its fields in its own table, so both need the update.

## Indexing blockers

The `indexing-blockers` skill only reads. It reports, page by page, what keeps the page out of Google and whose code
does it, then says what to change and who changes it.

### Three views

| View | Sees | Blind to |
|---|---|---|
| Outside: a paced script in Claude Code (`indexing-blockers/scripts/outside_view.py`) | What a visitor and a crawler get: status, redirects, robots tags and `X-Robots-Tag` headers, canonical, challenge pages, robots.txt, a sitemap sample | Who put a tag there; what the real Googlebot gets |
| Inside: the site plugin's diagnostics | WordPress's own setting, the SEO plugin's choices, which plugin, theme or core code added each tag or header | Anything in front of WordPress: the host's firewall, Cloudflare |
| Google: Search Console, from the person | What Google fetched and indexed | Why |

```mermaid
sequenceDiagram
    participant Claude
    participant Script as Outside script
    participant Plugin as Site plugin diagnostics
    participant You
    Claude->>Script: home page and the pages in question, up to 10
    Script-->>Claude: status, tags, headers, robots.txt, challenge pages
    Claude->>Plugin: one call per page
    Plugin-->>Claude: the site's settings, and whose code added each noindex
    Claude->>You: a verdict per page, and the Search Console check when needed
```

*One indexing check. Without a shell (Desktop chat), Claude fetches the pages itself instead of running the script.*

The diagnostics fetch the page from the site's own server with a one-use token and record, while WordPress builds
it, every callback that changes the robots value, the headers or robots.txt, every robots tag printed and every
`X-Robots-Tag` header sent. Each is named by the folder its code sits in: `plugin:{folder}`, `theme:{folder}`,
`mu-plugin:{file}`, `core` or `unknown`.

### What it can find

| Cause | How it shows | Named as |
|---|---|---|
| WordPress's "Discourage search engines" | Every page noindexed | `search_engines_discouraged`, and `core` (under Rank Math and All in One SEO the SEO plugin prints the tag, but the setting is the cause) |
| The SEO plugin, on one page | The page's own noindex | `plugin:wordpress-seo`, `plugin:seo-by-rank-math` or `plugin:all-in-one-seo-pack`, with the page's stored `noindex` |
| The SEO plugin, on a post type or archive | Every page of that type noindexed | The same, with the type in the plugin's noindex list |
| A theme or another plugin adding noindex or an `X-Robots-Tag` header | The tag or header, and the callback that added it | `theme:{folder}`, `plugin:{folder}` or `mu-plugin:{file}` |
| A header sent before WordPress's hooks run | The header, with no callback | `unknown` |
| A header the web server adds (Apache, nginx) | Only from outside | Nothing inside: the source is in front of WordPress |
| WordPress mid-update | 503 on every page | `maintenance_file` |
| A maintenance or coming-soon plugin | A 503 or a holding page; the request ends inside the plugin | `ended_in` the plugin, and `plugins_to_check` |
| A security plugin or firewall | A challenge, "access denied" or 401, 403, 429, 503 page from outside | `plugins_to_check` when a known plugin is active, otherwise the host or edge firewall |
| A page cache, firewall or host answering for WordPress | The diagnostics see no WordPress run at all (`trace: null`) | The answer's status, from in front of WordPress |
| robots.txt | A `Disallow` covering the page for Googlebot; a robots.txt answering a server error counts as disallowing everything | A real file in the site root, or the plugin whose filter added the rule |
| A canonical to another address | Not a block: Google is told to index the other address | The canonical |

The plugins it knows to name when the outside view shows a block:

| Kind | Plugin folders |
|---|---|
| Security | `wordfence`, `better-wp-security`, `all-in-one-wp-security-and-firewall`, `sucuri-scanner`, `wp-cerber`, `ninjafirewall`, `bulletproof-security`, `wp-simple-firewall`, `malcare-security`, `blackhole-bad-bots` |
| Maintenance | `wp-maintenance-mode`, `coming-soon`, `maintenance`, `under-construction-page`, `cmp-coming-soon-maintenance` |

Their settings are checked in wp-admin, by a person.

### The verdict

```mermaid
flowchart TD
    A{Browser fetch blocked or challenged?} -->|yes| R1[Blocked for everyone: the plugin named, or the host or edge firewall]
    A -->|no| B{Noindex tag or header?}
    B -->|source named inside| R2[Blocked by that plugin, theme or setting]
    B -->|source not seen inside| R3[Blocked from in front of WordPress, or unknown]
    B -->|no| C{robots.txt disallows the page?}
    C -->|yes| R4[Blocked by robots.txt]
    C -->|no| D{Canonical to another address?}
    D -->|yes| R5[Not blocked: Google indexes the other address]
    D -->|no| E{Only a fake-Googlebot fetch blocked?}
    E -->|yes| R6[Unproven: ask for Search Console]
    E -->|no| R7[No blocker found]
```

*The first question that answers yes decides a page's verdict.*

| Confidence | When |
|---|---|
| Confirmed | Seen from outside and attributed from inside |
| Likely | Seen in one view only |
| Unproven | Rests on a fetch that claims to be Googlebot; needs Search Console |

A page the outside script could not fetch, because its 25-request budget ran out, gets no verdict: it is listed as not
checked.

### The fake Googlebot trap

A request that says it is Googlebot but comes from our machine is a fake Googlebot, and firewalls block those on
purpose while the real Googlebot, known by Google's addresses, still gets through. So a page blocked for the browser
too is a real block; a page blocked only for the "claims to be" fetch is not a finding, and Claude asks for Search
Console instead. A security scanner that reports "Googlebot is blocked" from such a test proves nothing either.

### Search Console

Only Google can say what Google got. Claude asks the person for one of: URL Inspection on the address, then "Test
live URL" (what Google fetched, its status and whether indexing is allowed); or Settings, Crawl stats (host status
and response codes over the last weeks).

### What fixes each cause

Every fix is a separate change, shown first and made only after a yes:

| Cause | Fixed by |
|---|---|
| "Discourage search engines" | Claude, through WordPress's settings (`blog_public` 1), when the site's plugin is 0.19.0 or later; otherwise the person unticks it in wp-admin, Settings, Reading. Then one whole-site cache clear when pages still show the old tag |
| The SEO plugin, one page | `seo-fields`: `robots_index` to `index` or `default` |
| The SEO plugin, a post type or archive | `seo-fields` settings: `noindex.{type}` to `false` |
| Another plugin or the theme | Claude names the plugin and its setting; deactivating a plugin is a separate `manage` change after a yes |
| A maintenance or coming-soon plugin | The person turns it off in the plugin's settings |
| A robots.txt file | The person or the host edits or removes the file |
| The host or edge firewall | The person allows the crawler at the host or CDN |

Afterwards Claude clears the page's cache when it still shows the old version, and checks the page from outside again.

### How the outside script behaves

The script is careful with our clients' servers, some of which refuse everything after a burst:

- One request at a time, 2 seconds apart, at most 25 per run; redirect hops and crawler fetches count. Run once per
  question, never in a loop, for at most 10 pages.
- The "claims to be" fetches (Googlebot, Bingbot, GPTBot) go to the first address only, and do not follow redirects.
- Only `http` and `https` addresses on the domain itself are fetched; a redirect or sitemap pointing elsewhere is
  recorded, not followed. A host that resolves to a private or local address is refused, and each connection goes to
  the address that passed that check.
