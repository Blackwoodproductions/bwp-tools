#!/usr/bin/env python3
"""Send one domain's WordPress application password from a CSV to a cade-mcp password link, never printing it.

Usage:
  send_password.py CSV_PATH                        list each row's domain, site_url and username, never app_pass
  send_password.py PASSWORD_LINK CSV_PATH DOMAIN   send that domain's app_pass to the link
The CSV has a header row with the columns domain and app_pass (and site_url, username for the list), in any order.
"""

import csv
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

# Only cade-mcp's own links, fixed here and not configurable: a link anywhere else could be a way to collect the password.
LINK_BASE = "https://cade-mcp.imagehosting.space/wordpress-passwords/"
APPLICATION_PASSWORD = re.compile(r"[A-Za-z0-9]{24}")
SHOWN_COLUMNS = ("domain", "site_url", "username")


def rows(csv_path: str) -> list[dict[str, str]]:
    with open(csv_path, newline="", encoding="utf-8-sig") as handle:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]


def listing(csv_path: str) -> str:
    return "\n".join(" ".join(row.get(column, "") for column in SHOWN_COLUMNS) for row in rows(csv_path))


def send(link: str, csv_path: str, domain: str) -> str:
    if not re.fullmatch(re.escape(LINK_BASE) + r"[A-Za-z0-9_-]{20,}", link):
        sys.exit(f"refused: the link is not a password link under {LINK_BASE}; nothing was sent")
    matches = [row for row in rows(csv_path) if row.get("domain", "").lower() == domain.strip().lower()]
    if len(matches) != 1:
        sys.exit(f"refused: {len(matches)} rows for {domain} in {csv_path}, need exactly one; nothing was sent")
    password = "".join(matches[0].get("app_pass", "").split())
    if not APPLICATION_PASSWORD.fullmatch(password):
        sys.exit(f"refused: app_pass for {domain} is not 24 letters and digits (length {len(password)}); nothing was sent")
    request = urllib.request.Request(
        link, data=urllib.parse.urlencode({"application_password": password}).encode(),
        headers={"Accept": "application/json", "Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return json.dumps(json.load(response))
    except urllib.error.HTTPError as error:
        try:
            answer = json.load(error)
        except ValueError:
            answer = {}
        sys.exit(f"HTTP {error.code}: {answer.get('error', 'no answer from cade-mcp') if isinstance(answer, dict) else ''}")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        print(listing(sys.argv[1]))
    elif len(sys.argv) == 4:
        print(send(*sys.argv[1:]))
    else:
        sys.exit(__doc__)
