# probes/common.py
"""Shared helpers for source accessibility probes.

Ground rules every probe follows:
  * Check robots.txt before fetching any web page; skip the fetch if disallowed.
  * Never fetch pages from sites whose Terms of Service forbid automated access
    (those probes only check robots.txt and official API endpoints).
  * Keep it small: a handful of requests per source, with a pause between them.
  * Never try to get around a block (no browser spoofing, proxies or CAPTCHA solving).
"""
import html
import json
import re
import time
import urllib.robotparser
from urllib.parse import urlparse

import requests

UA = "review-source-assessment/0.1 (research probe)"
PAUSE = 2  # seconds between requests to the same source


def section(title):
    print(f"\n===== {title} =====")


def dump(label, obj, limit=3000):
    section(label)
    print(json.dumps(obj, indent=2, default=str, ensure_ascii=False)[:limit])


def robots_allows(url, ua=UA):
    """Return True/False per robots.txt, or None if robots.txt couldn't be read."""
    p = urlparse(url)
    robots_url = f"{p.scheme}://{p.netloc}/robots.txt"
    try:
        r = requests.get(robots_url, headers={"User-Agent": ua}, timeout=15)
    except requests.RequestException as e:
        print(f"[robots] {robots_url} -> error {type(e).__name__}")
        return None
    if r.status_code != 200:
        print(f"[robots] {robots_url} -> status {r.status_code}")
        return None
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(r.text.splitlines())
    allowed = rp.can_fetch(ua, url)
    print(f"[robots] {url} -> {'ALLOWED' if allowed else 'DISALLOWED'} for '*' agents")
    return allowed


def get(url, **kw):
    """GET with a polite UA; report status and content-type honestly."""
    headers = {"User-Agent": UA, **kw.pop("headers", {})}
    r = requests.get(url, headers=headers, timeout=20, **kw)
    ct = r.headers.get("content-type", "")
    print(f"[GET {url[:90]}] status={r.status_code} content-type={ct}")
    return r


def probe_unauth_api(url, **kw):
    """Hit an official API endpoint without credentials to confirm it exists
    and what it demands (401/403 = key required). Prints a short body."""
    r = get(url, **kw)
    print("body (first 300 chars):", r.text[:300].replace("\n", " "))
    return r


def page_text(url):
    """Fetch a page (robots permitting) and return visible text, or None."""
    if robots_allows(url) is False:
        print(f"[text] skipped {url}: robots.txt disallows")
        return None
    r = get(url)
    if r.status_code != 200:
        return None
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", r.text, flags=re.S | re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", t))
    return re.sub(r"\s+", " ", t)


def quote_terms(url, keywords, max_hits=4, width=160):
    """Fetch a terms/docs page and print short quotes around each keyword,
    so claims about terms or docs are backed by the page text we read."""
    t = page_text(url)
    if t is None:
        print(f"[terms] could not read {url}")
        return []
    hits = []
    for m in re.finditer("|".join(keywords), t, flags=re.I):
        s = max(0, m.start() - width)
        hits.append("..." + t[s:m.end() + width].strip() + "...")
        if len(hits) >= max_hits:
            break
    print(f"[terms] {url}: {len(hits)} quote(s) for {keywords}")
    for h in hits:
        print("   >", h)
    return hits


def run(label, fn):
    """Run one probe; never let one source break the whole run."""
    try:
        fn()
    except Exception as e:
        section(f"{label} FAILED")
        print(f"{type(e).__name__}: {e}")
    time.sleep(PAUSE)
