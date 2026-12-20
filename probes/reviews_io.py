# probes/reviews_io.py
"""REVIEWS.io: review platform used by e-commerce brands. Its merchant
reviews endpoint (used by on-site widgets) answers without a key; the
official developer API is documented as needing store + API keys."""
import time
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "reviews_io"
API = "https://api.reviews.io/merchant/reviews"
STORES = ["lookfantastic", "boohoo", "gymshark", "superdry", "the-body-shop"]


def main():
    section("robots.txt and terms")
    robots_allows(API)
    quote_terms("https://www.reviews.io/legal/termsconditions", ["scrap", "robot", "automated", "data mining"], 3, 120)
    time.sleep(PAUSE)

    section("Merchant reviews without a key")
    last = None
    for st in STORES:
        d = get(API, params={"store": st, "per_page": 3}).json()
        revs = d.get("reviews") or []
        print(f"{st}: stats={d.get('stats')} total_pages={d.get('total_pages')} newest={revs[0].get('date_created') if revs else None}")
        last = revs[0] if revs else last
        time.sleep(PAUSE)

    section("Pagination: page 0 vs page 5 for lookfantastic")
    ids = []
    for page in (0, 5):
        d = get(API, params={"store": "lookfantastic", "per_page": 20, "page": page}).json()
        ids.append({r["store_review_id"] for r in d.get("reviews") or []})
        print(f"page={page} got={len(ids[-1])}")
        time.sleep(PAUSE)
    print("overlap:", len(ids[0] & ids[1]))

    if last:
        dump("Sample review (raw)", last, 1500)


if __name__ == "__main__":
    main()
