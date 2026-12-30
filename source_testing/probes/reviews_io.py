# probes/reviews_io.py
"""REVIEWS.io: reviews of large companies, read through the store-review
endpoint that its developer docs say works without a key."""
import time
import tomllib
from pathlib import Path
import requests
from langdetect import DetectorFactory
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE
from probes.mozilla_addons import is_english

NAME = "reviews_io"
API = "https://api.reviews.io/reviews"
DOCS = "https://developer.reviews.io/reference/899f58c2c4431ec1000ec59a38b2916b.md"
CONFIG = Path(__file__).resolve().parents[2] / "data_ingestion/config/ingestion.toml"
NEW = {"the-aa": "roadside", "rac": "roadside", "esure": "insurance", "saga": "insurance and travel",
       "aviva": "insurance", "tesco-bank": "finance"}     # tested, not collected yet


def reviews(store, page=1, size=30):
    params = {"store": store, "type": "store_review", "per_page": size, "page": page, "sort": "date_desc"}
    try:
        return get(API, params=params).json()
    except requests.ConnectionError:      # connection dropped: wait and try once more
        time.sleep(5)
        return get(API, params=params).json()


def main():
    DetectorFactory.seed = 0
    section("robots.txt, terms and docs")
    robots_allows(API)
    quote_terms("https://www.reviews.io/legal/termsconditions", ["scrap", "robot", "automated", "data mining", "commercial use", "harvests"], 3, 120)
    quote_terms(DOCS, ["without an apikey"], 1, 160)
    time.sleep(PAUSE)

    section("Companies: all in the collector's config, then new ones")
    known = {k: v["category"] for k, v in tomllib.loads(CONFIG.read_text())["businesses"]["reviews_io"].items()}
    totals, sample = {}, None
    for group, stores in (("configured", known), ("new", {k: v for k, v in NEW.items() if k not in known})):
        count, stars_all, read, text, english = 0, [0] * 5, 0, 0, 0
        for store, category in stores.items():
            time.sleep(1)
            data = reviews(store)
            rows = data.get("reviews") or []
            ratings = (data.get("stats") or {}).get("ratings") or {}
            stars = [int(ratings.get(str(i), 0)) for i in range(1, 6)]
            bodies = [r["comments"] for r in rows if (r.get("comments") or "").strip()]
            print(f"  {store} ({category}): reviews={sum(stars)} stars_1_to_5={stars} read={len(rows)} with_text={len(bodies)} "
                  f"newest={rows[0]['date_created'][:10] if rows else None}")
            count, read, text = count + sum(stars), read + len(rows), text + len(bodies)
            english += sum(is_english(b) for b in bodies)
            stars_all = [a + b for a, b in zip(stars_all, stars)]
            totals[group] = (f"{group}: companies={len(stores)} reviews={count} stars_1_to_5={stars_all} "
                             f"newest_read={read} with_text={text} in_english={english}")
            sample = sample or next((r for r in rows if r.get("comments")), None)
    print("\n".join(totals.values()))

    section("Paging: page 1 vs page 2 of rac")
    a, b = ({(r["date_created"], r["comments"]) for r in reviews("rac", page)["reviews"]} for page in (1, 2))
    print(f"page 1: {len(a)} different reviews; page 2: {len(b)}; on both: {len(a & b)}")

    if sample:
        dump("Sample review (no reviewer fields)", {k: sample.get(k) for k in ("rating", "title", "comments", "date_created")}, 900)


if __name__ == "__main__":
    main()
