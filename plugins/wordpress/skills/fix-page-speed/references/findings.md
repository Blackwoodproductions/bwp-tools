# PageSpeed findings: what each means and who can fix it

A finding is one thing Google's Lighthouse flagged on a page. CADE stores each as a headline: `id`, `title`, `group`,
`score`, `display_value`, `savings` (`lcp_ms`, `fcp_ms`, `tbt_ms`, `cls`), `item_count` and `failed_checks`. It says
what is wrong and how much, **never which files or images**. So an image finding reads "5 images", not which five.

Two groups:

- **WordPress**: can be changed from WordPress. Only the first row is changed today, inside a PageSpeed fixes job,
  for images from the site's media library, on any theme or page builder. The rest of this group arrives
  in later versions: say what would change and where, and that a person does it until then.
- **Person**: needs someone to work on the theme, a plugin or the server. Say where the work is done.

| Finding id | In plain words | Group | Where the work is done |
|---|---|---|---|
| `image-delivery-insight` | Images are larger, heavier or in an older format than the page needs | WordPress, with a caveat | A WebP copy uploaded and swapped in by the site's plugin, wherever WordPress prints the image. A PageSpeed fixes job does it for a JPEG, PNG or WebP from the media library, on any theme or page builder: site-wide at the same size, or narrower on one page. An image from the theme's or a plugin's own files, from another site, or only in a stylesheet is a person's |
| `unsized-images` | Images without a width and height, so the page jumps as they load | WordPress, in a later version | The image tag in post or page content, or the page builder's image setting. Theme images are a person's |
| `lcp-discovery-insight` | The page's main image is found late by the browser, or not marked as important | WordPress, in part, in a later version | An image in content can be marked high priority. A CSS background image cannot be made discoverable from here |
| `cls-culprits-insight` | Elements that shift the layout as the page loads | WordPress, in part, in a later version | A rule in the site-wide CSS, when the element is known. A shift caused by a script or an ad is a person's |
| `render-blocking-insight` | Stylesheets and scripts that hold up the first paint | Person | Theme and plugins: defer or inline them, usually with a performance plugin |
| `unused-css-rules` | Stylesheets that load rules the page never uses | Person | Theme and plugins |
| `unused-javascript` | Scripts that load code the page never runs | Person | Theme and plugins |
| `unminified-css` | Stylesheets not compressed | Person | A performance or cache plugin's minify setting |
| `unminified-javascript` | Scripts not compressed | Person | A performance or cache plugin's minify setting |
| `legacy-javascript-insight` | Scripts carrying code for browsers nobody uses now | Person | The plugin or theme that ships them, or its update |
| `duplicated-javascript-insight` | The same script library loaded more than once | Person | Two plugins, or a plugin and the theme, each bundling it |
| `cache-insight` | Files served with short or no browser cache lifetimes | Person | Server or cache-plugin configuration. Third-party files (analytics, fonts, chat) cannot be changed at all |
| `font-display-insight` | Web fonts that hide text until they load | Person | The theme's or page builder's font settings, or where the font is loaded from |
| `document-latency-insight` | The page itself is slow to arrive: server response, redirects or no compression | Person | Hosting, a page cache, the server's compression setting |
| `forced-reflow-insight` | Scripts that make the browser lay the page out again and again | Person | The script named, in the theme or a plugin |
| `bootup-time` | A lot of time spent running scripts | Person | Fewer or lighter plugins and third-party scripts |
| `mainthread-work-breakdown` | The browser is kept busy for a long time building the page | Person | The same as `bootup-time`; it is the total, not a separate fault |
| `total-byte-weight` | The whole page is heavy to download | Person | It is a total, not a list of things to fix. When an image finding is also present, images are usually most of it: point to that finding, and do not count the images twice |

## Rules

- **A finding not in the table** goes under Person, named by its id, with Google's own `title`. Google adds audits;
  this table is not a closed list.
- **`total-byte-weight`, `bootup-time`, `mainthread-work-breakdown`, `font-display-insight`, `forced-reflow-insight`
  and `legacy-javascript-insight`** were sorted on judgement: they come from scripts, fonts and totals that page
  content does not control.
- **"With a caveat" matters.** For the image finding, say plainly that it is not known, until a job reads the page,
  whether its images sit where this version can change them. Do not promise they can be changed.
- **Savings are estimates and overlap.** Never add savings across findings, and never promise a score.
- **`lcp`** on a page (`element`, and `phases` with `ms`) is not a finding. Its phases are observed times and do not
  add up to the LCP the metric reports; compare their shares, not their sum.
- **Content CADE published is always Person**, whatever the finding: see SKILL.md, "Plan a page".

## Things that slow a site without a finding of their own

These have no finding id, so they never appear in a count. Mention one only when the person asks what else could
help: images below the fold that are not lazy-loaded, and a blog page set to show a great many posts. Both can be
changed from WordPress by a person; neither is changed by this skill.
