"""What a visitor and a crawler get from a site: status, redirects, robots tags and headers, canonical, challenge
pages, robots.txt and a sitemap sample. Reads only, one request at a time, 2 seconds apart, 25 requests at most.

    python outside_view.py DOMAIN [ADDRESS ...]    # up to 10 paths or addresses on DOMAIN; the home page by default
    python outside_view.py --selftest

Prints one JSON document. Fetches that send a crawler's user agent are "claims to be" fetches: a firewall may block
them on purpose while the real crawler, known by its addresses, still gets through.
"""

from __future__ import annotations

import http.client
import ipaddress
import json
import re
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser

PAUSE_SECONDS = 2
MAX_REQUESTS = 25
MAX_ADDRESSES = 10
MAX_REDIRECTS = 5
MAX_BODY_BYTES = 2_000_000
TIMEOUT_SECONDS = 20
SITEMAP_SAMPLE = 3

BROWSER = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
CLAIMS_TO_BE = {
    "googlebot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Googlebot/2.1; +http://www.google.com/bot.html) Chrome/131.0.0.0 Safari/537.36",
    "bingbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/131.0.0.0 Safari/537.36",
    "gptbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; GPTBot/1.1; +https://openai.com/gptbot",
}

CHALLENGE_TITLES = re.compile(
    r"just a moment|attention required|access denied|forbidden|not acceptable|security check|ddos-guard|"
    r"one moment, please|checking your browser|sucuri website firewall|captcha|are you a robot",
    re.IGNORECASE,
)
CHALLENGE_BODY = re.compile(
    r"cf-chl-|/__challenge|your access to this site has been limited|_Incapsula_Resource", re.IGNORECASE
)
BLOCK_STATUSES = {401, 403, 406, 429, 503}
SHORT_PAGE = 30_000


class Budget:
    """Spaces requests 2 seconds apart and stops at 25."""

    def __init__(self) -> None:
        self.used = 0
        self._last = 0.0

    def take(self) -> bool:
        if self.used >= MAX_REQUESTS:
            return False
        wait = self._last + PAUSE_SECONDS - time.monotonic()
        if self.used and wait > 0:
            time.sleep(wait)
        self.used += 1
        self._last = time.monotonic()
        return True


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _pinned(base: type[http.client.HTTPConnection], address: str) -> type[http.client.HTTPConnection]:
    """A connection class that connects to ``address`` (the one the public check passed), keeping the host name for
    the Host header and TLS, so a second DNS answer cannot send the request to a private address."""

    class Pinned(base):  # type: ignore[valid-type, misc]
        def connect(self) -> None:
            self.sock = socket.create_connection((address, self.port), self.timeout)
            if isinstance(self, http.client.HTTPSConnection):
                self.sock = self._context.wrap_socket(self.sock, server_hostname=self.host)

    return Pinned


def _opener(address: str) -> urllib.request.OpenerDirector:
    """HTTP and HTTPS only, pinned to ``address``: no file:, ftp: or data: handler, whatever an answer points to."""

    class PinnedHTTP(urllib.request.HTTPHandler):
        def http_open(self, req):  # type: ignore[no-untyped-def]
            return self.do_open(_pinned(http.client.HTTPConnection, address), req)

    class PinnedHTTPS(urllib.request.HTTPSHandler):
        def https_open(self, req):  # type: ignore[no-untyped-def]
            return self.do_open(_pinned(http.client.HTTPSConnection, address), req, context=self._context)

    opener = urllib.request.OpenerDirector()
    for handler in (
        PinnedHTTP,
        PinnedHTTPS,
        _NoRedirect,
        urllib.request.HTTPErrorProcessor,
        urllib.request.HTTPDefaultErrorHandler,
    ):
        opener.add_handler(handler())
    return opener


def on_site(url: str, domain: str) -> bool:
    """An http or https address on ``domain``, with or without www."""
    parts = urllib.parse.urlsplit(url)
    return parts.scheme in ("http", "https") and (parts.hostname or "").removeprefix("www.") == domain.removeprefix(
        "www."
    )


def public_address(host: str) -> str:
    """The address to connect to, when every address the host resolves to is public (no loopback, private, link-local
    or reserved address). Raises ValueError when one is not, OSError when the lookup fails."""
    addresses = [info[4][0] for info in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)]
    if not addresses or not all(ipaddress.ip_address(address.split("%")[0]).is_global for address in addresses):
        raise ValueError(host)
    return addresses[0]


class PageTags(HTMLParser):
    """Title, robots and googlebot meta tags, and the canonical link of a page."""

    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self.robots: list[str] = []
        self.googlebot: list[str] = []
        self.canonical: list[str] = []
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name.lower(): (value or "") for name, value in attrs}
        name = values.get("name", "").lower()
        if tag == "meta" and name in ("robots", "googlebot"):
            getattr(self, name).append(values.get("content", ""))
        elif tag == "link" and "canonical" in values.get("rel", "").lower().split():
            self.canonical.append(values.get("href", ""))
        self._in_title = tag == "title" and not self.title

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False


def fetch(budget: Budget, url: str, user_agent: str) -> dict:
    """One GET, redirects not followed: status, headers and body text, or an error."""
    try:
        address = public_address(urllib.parse.urlsplit(url).hostname or "")
    except ValueError:
        return {"error": "the host resolves to a private or local address; not fetched"}
    except OSError as error:
        return {"error": f"lookup failed: {error}"}
    if not budget.take():
        return {"skipped": f"request budget of {MAX_REQUESTS} used"}
    request = urllib.request.Request(url, headers={"User-Agent": user_agent, "Accept": "text/html,*/*;q=0.8"})
    try:
        response = _opener(address).open(request, timeout=TIMEOUT_SECONDS)
    except urllib.error.HTTPError as error:
        response = error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        return {"error": str(getattr(error, "reason", error))}
    with response:
        body = response.read(MAX_BODY_BYTES).decode(response.headers.get_content_charset() or "utf-8", "replace")
        return {"status": response.status, "headers": response.headers, "body": body}


def follow(budget: Budget, url: str, user_agent: str, domain: str) -> tuple[dict, list[dict]]:
    """Fetches the address and each redirect after it on ``domain``, up to 5: the last answer and every hop before it.
    A redirect off the domain is recorded, not followed."""
    chain: list[dict] = []
    answer = fetch(budget, url, user_agent)
    while 300 <= answer.get("status", 0) < 400 and len(chain) < MAX_REDIRECTS:
        location = urllib.parse.urljoin(url, answer["headers"].get("Location", ""))
        if location == url or location in (hop["address"] for hop in chain):
            chain.append({"address": url, "status": answer["status"], "location": location})
            return {"address": url, "error": "redirect without a new Location, or a loop; stopped"}, chain
        chain.append({"address": url, "status": answer["status"], "location": location})
        if not on_site(location, domain):
            return {"address": url, "error": f"redirects off {domain}; not followed"}, chain
        url = location
        answer = fetch(budget, url, user_agent)
    return answer | {"address": url}, chain


def page_view(answer: dict) -> dict:
    """What one answer says about indexing."""
    if "status" not in answer:
        return {key: answer[key] for key in ("address", "error", "skipped") if key in answer}
    tags = PageTags()
    tags.feed(answer["body"])
    return {
        "address": answer["address"],
        "status": answer["status"],
        "x_robots_tag": answer["headers"].get_all("X-Robots-Tag") or [],
        "meta_robots": tags.robots,
        "meta_googlebot": tags.googlebot,
        "canonical": tags.canonical,
        "title": tags.title.strip()[:120],
        "challenge": challenge(answer["status"], tags.title, answer["body"]),
    }


def challenge(status: int, title: str, body: str) -> str | None:
    """Why the answer looks like a challenge or block page rather than the site's page, or None."""
    if CHALLENGE_BODY.search(body):
        return "challenge markers in the page"
    if CHALLENGE_TITLES.search(title) and len(body) < SHORT_PAGE:
        return f"short page titled {title.strip()[:80]!r}"
    if status in BLOCK_STATUSES and len(body) < SHORT_PAGE:
        return f"short {status} page"
    return None


def robots_rules(text: str, agent: str) -> list[tuple[str, str]]:
    """The allow and disallow rules of the group for ``agent``, or of ``*`` when no group names it."""
    groups: dict[str, list[tuple[str, str]]] = {}
    current: list[str] = []
    in_rules = False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        field, _, value = line.partition(":")
        field, value = field.strip().lower(), value.strip()
        if field == "user-agent":
            if in_rules:
                current, in_rules = [], False
            current.append(value.lower())
            for name in current:
                groups.setdefault(name, [])
        elif field in ("allow", "disallow") and current:
            in_rules = True
            for name in current:
                groups[name].append((field, value))
    return groups.get(agent.lower(), groups.get("*", []))


def robots_allows(rules: list[tuple[str, str]], path: str) -> bool:
    """Google's rule: the longest matching pattern wins, allow on a tie; `*` matches anything, `$` ends the path."""
    best_length, allowed = -1, True
    for field, pattern in rules:
        if not pattern:
            continue
        regex = re.escape(pattern).replace(r"\*", ".*")
        regex = regex[:-2] + "$" if regex.endswith(r"\$") else regex
        if re.match(regex, path) and (len(pattern) > best_length or (len(pattern) == best_length and field == "allow")):
            best_length, allowed = len(pattern), field == "allow"
    return allowed


def robots_txt_view(budget: Budget, origin: str, domain: str) -> tuple[dict, str]:
    answer, chain = follow(budget, origin + "/robots.txt", BROWSER, domain)
    if "status" not in answer:
        return page_view(answer), ""
    # RFC 9309: a robots.txt that answers a server error means disallow everything.
    text = answer["body"] if answer["status"] == 200 else ("User-agent: *\nDisallow: /" if answer["status"] >= 500 else "")
    is_html = "html" in answer["headers"].get_content_type() or text.lstrip().startswith("<")
    text = "" if is_html else text
    return {
        "status": answer["status"],
        "redirects": chain,
        "is_html": is_html,
        "googlebot_rules": robots_rules(text, "googlebot"),
        "all_rules": robots_rules(text, "*"),
        "sitemaps": re.findall(r"(?im)^\s*sitemap:\s*(\S+)", text),
    }, text


def sitemap_view(budget: Budget, origin: str, named: list[str], domain: str) -> dict:
    """The first sitemap robots.txt names on the domain, else /sitemap.xml; entries off the domain are skipped."""
    address = next((url for url in named if on_site(url, domain)), origin + "/sitemap.xml")
    answer, chain = follow(budget, address, BROWSER, domain)
    if "status" not in answer:
        return page_view(answer)
    locations = [url for url in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", answer["body"]) if on_site(url, domain)]
    view = {
        "address": answer["address"],
        "status": answer["status"],
        "redirects": chain,
        "is_index": "<sitemapindex" in answer["body"],
    }
    if view["is_index"] and locations:
        child, _ = follow(budget, locations[0], BROWSER, domain)
        view["first_child"] = locations[0]
        locations = [
            url for url in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", child.get("body", "")) if on_site(url, domain)
        ]
    view["sample"] = [
        page_view(follow(budget, location, BROWSER, domain)[0]) for location in locations[:SITEMAP_SAMPLE]
    ]
    return view


def address_view(budget: Budget, domain: str, address: str, rules: list[tuple[str, str]], crawlers: bool) -> dict:
    answer, chain = follow(budget, address, BROWSER, domain)
    path = urllib.parse.urlsplit(address)
    view = {
        "requested": address,
        "robots_txt_allows_googlebot": robots_allows(
            rules, (path.path or "/") + (f"?{path.query}" if path.query else "")
        ),
        "browser": page_view(answer) | {"redirects": chain},
    }
    if crawlers:
        view["claims_to_be"] = {
            name: page_view(fetch(budget, address, agent) | {"address": address}) | {"redirects": "not followed"}
            for name, agent in CLAIMS_TO_BE.items()
        }
    return view


def addresses_for(domain: str, given: list[str]) -> list[str]:
    origin = f"https://{domain}"
    addresses = [urllib.parse.urljoin(origin + "/", item) for item in (given or ["/"])][:MAX_ADDRESSES]
    for address in addresses:
        if not on_site(address, domain):
            raise SystemExit(f"not on {domain}: {address}")
    return addresses


def outside_view(domain: str, given: list[str]) -> dict:
    domain = domain.lower().removeprefix("https://").removeprefix("http://").strip("/")
    origin, budget = f"https://{domain}", Budget()
    addresses = addresses_for(domain, given)
    robots, text = robots_txt_view(budget, origin, domain)
    rules = robots_rules(text, "googlebot")
    pages = [
        address_view(budget, domain, address, rules, crawlers=index == 0) for index, address in enumerate(addresses)
    ]
    return {
        "domain": domain,
        "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "robots_txt": robots,
        "addresses": pages,
        "sitemap": sitemap_view(budget, origin, robots.get("sitemaps", []), domain),
        "requests": budget.used,
        "note": "claims_to_be fetches send a crawler's user agent from this machine; a block there alone proves nothing",
    }


def _selftest() -> int:
    text = "User-agent: *\nDisallow: /wp-admin/\nAllow: /wp-admin/admin-ajax.php\n\nUser-agent: Googlebot\nUser-agent: Bingbot\nDisallow: /*?s=\nDisallow: /private$\n"
    google, everyone = robots_rules(text, "Googlebot"), robots_rules(text, "SomeBot")
    assert google == [("disallow", "/*?s="), ("disallow", "/private$")], google
    assert robots_rules(text, "bingbot") == google, "a group may name several agents"
    assert not robots_allows(everyone, "/wp-admin/edit.php") and robots_allows(everyone, "/wp-admin/admin-ajax.php")
    assert not robots_allows(google, "/?s=teeth") and robots_allows(google, "/wp-admin/"), (
        "the googlebot group replaces *"
    )
    assert not robots_allows(google, "/private") and robots_allows(google, "/private/page")
    assert robots_allows([("disallow", "/page"), ("allow", "/page")], "/page"), "allow wins a tie"
    assert robots_allows(robots_rules("User-agent: *\nDisallow:\n", "googlebot"), "/"), "an empty disallow allows all"

    tags = PageTags()
    tags.feed(
        '<title>Home</title><meta content="noindex, follow" name="robots"><link href="https://a.test/" rel="canonical">'
    )
    assert (tags.title, tags.robots, tags.canonical) == ("Home", ["noindex, follow"], ["https://a.test/"])

    assert challenge(403, "Just a moment...", "<html>") and challenge(200, "x", '<form id="cf-chl-widget">')
    assert challenge(200, "Home", "x" * 40_000) is None and challenge(503, "Maintenance", "short") == "short 503 page"
    assert addresses_for("a.test", ["/about/", "https://www.a.test/x"]) == [
        "https://a.test/about/",
        "https://www.a.test/x",
    ]
    assert on_site("http://www.a.test/x", "a.test") and not on_site("file:///etc/passwd", "a.test")
    assert not on_site("https://a.test.evil.test/", "a.test") and not on_site("ftp://a.test/", "a.test")
    for private in ("localhost", "169.254.169.254", "10.0.0.1"):
        try:
            public_address(private)
        except ValueError:
            continue
        raise AssertionError(f"{private} must be refused")
    try:
        addresses_for("a.test", ["https://b.test/"])
    except SystemExit:
        pass
    else:
        raise AssertionError("another host must be refused")
    print("selftest ok")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--selftest"]:
        return _selftest()
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    print(json.dumps(outside_view(argv[0], argv[1:]), indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
