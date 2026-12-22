# probes/apple_appstore.py
"""Apple App Store public RSS feed.
Claims to verify: ~10 pages x 50 = 500 review cap per storefront; the cap is
per country, so looping countries multiplies volume."""
import time
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "apple_appstore"
APP_ID = "310633997"  # WhatsApp
URL = ("https://itunes.apple.com/{cc}/rss/customerreviews/page={page}/"
       "id={app}/sortby=mostrecent/json")


def reviews_on(cc, page):
    r = get(URL.format(cc=cc, page=page, app=APP_ID))
    if r.status_code != 200:
        return []
    return [e for e in r.json().get("feed", {}).get("entry", []) if "im:rating" in e]


def main():
    section("robots.txt and Apple Media Services terms")
    robots_allows(URL.format(cc="us", page=2, app=APP_ID))
    quote_terms("https://www.apple.com/legal/internet-services/itunes/us/terms.html",
                ["to scrape, copy"], 1, 330)
    time.sleep(PAUSE)

    section("Page-depth test (us): reviews per page, pages 1-11")
    counts = {}
    for page in range(1, 12):
        revs = reviews_on("us", page)
        counts[page] = len(revs)
        print(f"page={page} reviews={len(revs)}"
              + (f" oldest={revs[-1]['updated']['label']}" if revs else ""))
        time.sleep(PAUSE)
    print("total_reachable:", sum(counts.values()))

    section("Quirk check: feed URL with no page number")
    r = get(f"https://itunes.apple.com/us/rss/customerreviews/id={APP_ID}/sortby=mostrecent/json")
    print("reviews:", len([e for e in r.json().get("feed", {}).get("entry", []) if "im:rating" in e]))
    time.sleep(PAUSE)

    section("Per-country test: does each storefront give different reviews?")
    seen = {}
    for cc in ("us", "gb", "de", "jp"):
        revs = reviews_on(cc, 2)  # page 2: page 1 was empty for us on 2026-12-19
        seen[cc] = {e["id"]["label"] for e in revs}
        print(f"cc={cc} reviews={len(revs)} sample_title={revs[0]['title']['label'][:60]!r}" if revs else f"cc={cc} none")
        time.sleep(PAUSE)
    print("overlap us/gb:", len(seen["us"] & seen["gb"]), "of", len(seen["us"]))

    revs = reviews_on("us", 2)
    if revs:
        dump("Sample review (raw)", revs[0], 1500)


if __name__ == "__main__":
    main()
