#!/usr/bin/env python3
"""Send one domain's WordPress application password from a CSV to a cade-mcp password link, never printing it.

Usage: send_password.py PASSWORD_LINK CSV_PATH DOMAIN   (the CSV has the columns domain and app_pass)
"""

import csv
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

# Only cade-mcp's own links: a link from anywhere else could be a way to collect the password.
LINK_BASE = os.environ.get("WP_PASSWORD_LINK_BASE", "https://cade-mcp.imagehosting.space/wordpress-passwords/")
APPLICATION_PASSWORD = re.compile(r"[A-Za-z0-9]{24}")


def send(link: str, csv_path: str, domain: str) -> str:
    if not re.fullmatch(re.escape(LINK_BASE) + r"[A-Za-z0-9_-]{20,}", link):
        sys.exit(f"refused: the link is not a password link under {LINK_BASE}; nothing was sent")
    with open(csv_path, newline="", encoding="utf-8-sig") as handle:
        rows = [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]
    matches = [row for row in rows if row.get("domain", "").lower() == domain.strip().lower()]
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
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    print(send(*sys.argv[1:]))
