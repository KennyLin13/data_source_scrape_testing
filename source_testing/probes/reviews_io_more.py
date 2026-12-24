# probes/reviews_io_more.py
"""More large companies on REVIEWS.io that the collector does not have yet.
Reads the newest 200 reviews of each and counts adverts posted as reviews."""
import re
import time
from probes.common import section
from probes.reviews_io import reviews

NAME = "reviews_io_more"
STORES = {"amazon": "marketplace", "tesco": "supermarket", "sainsburys": "supermarket", "next": "retail", "primark": "retail",
          "adidas": "retail", "hm": "retail", "lastminute-com": "travel", "jet2holidays": "travel", "expedia": "travel"}
ADVERT = re.compile(r"customer (?:service|support|care)[^.]{0,40}number|\b1\W{0,3}8\d\d\W{1,3}\d{3}|live person|crypto|bitcoin|"
                    r"investment account|recovery (?:agent|expert|team)|g\W?mail\W{0,3}c\W?om", re.I)


def main():
    section("Newest 200 reviews of each company")
    for store, category in STORES.items():
        rows = []
        for page in (1, 2):
            time.sleep(1)
            data = reviews(store, page, 100)
            rows += data.get("reviews") or []
        ratings = (data.get("stats") or {}).get("ratings") or {}
        stars = [int(ratings.get(str(i)) or 0) for i in range(1, 6)]
        text = [f"{r.get('title') or ''} {r['comments']}" for r in rows if (r.get("comments") or "").strip()]
        print(f"  {store} = {data.get('store_name')} ({category}): reviews={sum(stars)} stars_1_to_5={stars} read={len(rows)} "
              f"with_text={len(text)} look_like_adverts={sum(bool(ADVERT.search(t)) for t in text)} "
              f"dates={rows[-1]['date_created'][:10]}..{rows[0]['date_created'][:10]}")


if __name__ == "__main__":
    main()
