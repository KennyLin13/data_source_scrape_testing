# probes/restricted_sites.py
"""Sources whose Terms of Service forbid scraping, or that only offer keyed APIs.
For these we do NOT fetch review pages. Each check only:
  1. reads robots.txt for a typical review URL, and
  2. calls the official API endpoint (if one exists) without a key, to confirm
     what it requires.
The ToS notes are documented claims from each site's terms, not tested."""
import time
from probes.common import robots_allows, probe_unauth_api, section, PAUSE

SITES = {
    "amazon": {
        "review_url": "https://www.amazon.com/product-reviews/B0BSHF7WHW/",
        "api": None,
        "tos": "Conditions of Use forbid robots/data mining. Product Advertising "
               "API does not return review text.",
    },
    "walmart": {
        "review_url": "https://www.walmart.com/reviews/product/5113175776",
        "api": None,
        "tos": "Terms of Use forbid automated access. Official Reviews API is for "
               "Marketplace sellers about their own items only.",
    },
    "ebay": {
        "review_url": "https://www.ebay.com/urw/product-reviews/19034243329",
        "api": "https://api.ebay.com/buy/browse/v1/item_summary/search?q=headphones",
        "tos": "User Agreement forbids scraping. Official APIs (Browse, Catalog, "
               "Feedback) return listings and seller feedback, not product review text.",
    },
    "yelp": {
        "review_url": "https://www.yelp.com/biz/tartine-bakery-san-francisco",
        "api": "https://api.yelp.com/v3/businesses/tartine-bakery-san-francisco/reviews",
        "tos": "Terms forbid scraping. Fusion API returns 3 excerpts (~160 chars) "
               "per business; paid plans only after trial.",
    },
    "tripadvisor": {
        "review_url": "https://www.tripadvisor.com/Hotel_Review-g60763-d93589-Reviews.html",
        "api": "https://api.content.tripadvisor.com/api/v1/location/93589/reviews?language=en",
        "tos": "Terms forbid scraping. Content API returns up to 5 most recent "
               "reviews per location, no pagination.",
    },
    "reddit": {
        "review_url": "https://www.reddit.com/r/BuyItForLife/top/",
        "api": "https://oauth.reddit.com/r/BuyItForLife/top",
        "tos": "Data API needs OAuth app registration; free tier is non-commercial "
               "only, commercial use needs a separate agreement. No star ratings.",
    },
    "imdb": {
        "review_url": "https://www.imdb.com/title/tt0111161/reviews/",
        "api": "https://datasets.imdbws.com/",
        "tos": "Conditions of Use forbid scraping. Official datasets are "
               "non-commercial and contain ratings aggregates, not review text.",
    },
    "goodreads": {
        "review_url": "https://www.goodreads.com/book/show/4671.The_Great_Gatsby",
        "api": None,
        "tos": "Public API closed to new keys since Dec 2020. Terms forbid scraping.",
    },
}


def make_probe(name, cfg):
    def main():
        section(f"{name}: documented terms (claim, not tested)")
        print(cfg["tos"])
        section(f"{name}: robots.txt check for a review page")
        robots_allows(cfg["review_url"])
        print("Review page NOT fetched: terms forbid automated access.")
        if cfg["api"]:
            time.sleep(PAUSE)
            section(f"{name}: official API without credentials")
            probe_unauth_api(cfg["api"])
    return main


PROBES = {name: make_probe(name, cfg) for name, cfg in SITES.items()}

if __name__ == "__main__":
    for name, fn in PROBES.items():
        fn()
        time.sleep(PAUSE)
