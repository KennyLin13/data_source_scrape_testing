# probes/bluesky.py
"""Bluesky public AppView search. Open social network: public posts about
brands and services. No ratings - mentions, not reviews."""
import time
from probes.common import get, section, quote_terms, PAUSE

NAME = "bluesky"
API = "https://api.bsky.app/xrpc/app.bsky.feed.searchPosts"


def main():
    section("Terms")
    quote_terms("https://bsky.social/about/support/tos", ["scrap", "automated", "machine learning", "train"], 3, 120)
    time.sleep(PAUSE)
    for q in ("customer service", "Delta Air Lines", "Samsung washer"):
        section(f"searchPosts q={q!r}")
        r = get(API, params={"q": q, "limit": 25, "sort": "latest"})
        if not r.ok:
            print("body:", r.text[:200])
            continue
        posts = r.json().get("posts", [])
        print("got:", len(posts), "cursor:", bool(r.json().get("cursor")))
        for p in posts[:3]:
            print(f"- {p['record'].get('createdAt')} {p['record'].get('text', '')[:120]!r}")
        time.sleep(PAUSE)


if __name__ == "__main__":
    main()
