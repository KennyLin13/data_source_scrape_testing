# probes/restricted_sites.py
"""Sources with no permitted keyless route to review text.
For each one we do NOT fetch review pages. Each check:
  1. reads robots.txt for a typical review URL,
  2. fetches the site's terms / API docs page and prints the exact clause
     (so the claim is backed by text we read, not by a search result), and
  3. calls the official API endpoint (if any) without credentials, to confirm
     the endpoint exists and what it demands.
If a terms page cannot be read (blocked or robots.txt disallows), that is
reported as "not verified"."""
import time
from probes.common import robots_allows, probe_unauth_api, quote_terms, section, PAUSE

BAN = ["robot", "scrap", "data mining", "automated"]

SITES = {
    "amazon": {
        "review_url": "https://www.amazon.com/product-reviews/B0BSHF7WHW/",
        "quotes": [("https://www.amazon.com/gp/help/customer/display.html?nodeId=508088", ["robot", "data mining"])],
        "api": None,
    },
    "walmart": {
        "review_url": "https://www.walmart.com/reviews/product/5113175776",
        "quotes": [("https://www.walmart.com/help/article/walmart-com-terms-of-use/3b75080af40340d6bbd596f116fae5a0", ["scrap", "data mining", "spider"]),
                   ("https://developer.walmart.com/us-marketplace/docs/reviews-api-overview", ["seller", "Marketplace"])],
        "api": None,
    },
    "ebay": {
        "review_url": "https://www.ebay.com/urw/product-reviews/19034243329",
        "quotes": [("https://www.ebay.com/help/policies/member-behaviour-policies/user-agreement?id=4259", ["use any robot, spider, scraper"])],
        "api": "https://api.ebay.com/buy/browse/v1/item_summary/search?q=headphones",
    },
    "yelp": {
        "review_url": "https://www.yelp.com/biz/tartine-bakery-san-francisco",
        "quotes": [("https://terms.yelp.com/tos/en_us/20200101_en_us/", ["Use any robot, spider"]),
                   ("https://docs.developer.yelp.com/docs/fusion-faq", ["Three review excerpts"])],
        "api": "https://api.yelp.com/v3/businesses/tartine-bakery-san-francisco/reviews",
    },
    "tripadvisor": {
        "review_url": "https://www.tripadvisor.com/Hotel_Review-g60763-d93589-Reviews.html",
        "quotes": [("https://tripadvisor.mediaroom.com/us-terms-of-use", ["using any robot, spider, scraper"]),
                   ("https://tripadvisor-content-api.readme.io/reference/getlocationreviews", ["up to 5"])],
        "api": "https://api.content.tripadvisor.com/api/v1/location/93589/reviews?language=en",
    },
    "trustpilot": {
        "review_url": "https://www.trustpilot.com/review/amazon.com",
        "quotes": [("https://legal.trustpilot.com/for-reviewers/end-user-terms-and-conditions", ["screen scrapers"])],
        "api": "https://api.trustpilot.com/v1/business-units/find?name=amazon.com",
    },
    "google_places": {
        "review_url": "https://www.google.com/maps/place/Tartine+Bakery",
        "quotes": [("https://developers.google.com/maps/documentation/places/web-service/reference/rest/v1/places", ["A maximum of 5 reviews"])],
        "api": "https://places.googleapis.com/v1/places/ChIJj61dQgK6j4AR4GeTYWZsKWw?fields=reviews",
    },
    "etsy": {
        "review_url": "https://www.etsy.com/shop/CaitlynMinimalist/reviews",
        "quotes": [("https://www.etsy.com/legal/api", ["commercial", "machine learning"])],
        "api": "https://openapi.etsy.com/v3/application/shops/1/reviews",
    },
    "bazaarvoice": {  # review widget provider for many retailers (Target, Home Depot, Sephora...)
        "review_url": "https://api.bazaarvoice.com/data/reviews.json",
        "quotes": [("https://developers.bazaarvoice.com/v1.0-ConversationsAPI/docs/getting-started", ["passkey", "client"])],
        "api": "https://api.bazaarvoice.com/data/reviews.json?apiversion=5.4&filter=productid:1",
    },
    "reddit": {
        "review_url": "https://www.reddit.com/r/BuyItForLife/top/",
        "quotes": [("https://redditinc.com/policies/data-api-terms", ["for commercial purposes"])],
        "api": "https://oauth.reddit.com/r/BuyItForLife/top",
    },
    "imdb": {
        "review_url": "https://www.imdb.com/title/tt0111161/reviews/",
        "quotes": [("https://www.imdb.com/conditions", BAN),
                   ("https://developer.imdb.com/non-commercial-datasets/", ["personal and non-commercial", "title.ratings.tsv"])],
        "api": None,
    },
    "goodreads": {
        "review_url": "https://www.goodreads.com/book/show/4671.The_Great_Gatsby",
        "quotes": [("https://www.goodreads.com/about/terms", ["data mining, robots"]),
                   ("https://www.goodreads.com/api", ["no longer issuing"])],
        "api": None,
    },
    "cpsc_saferproducts": {  # US product-safety incident reports (physical products)
        "review_url": "https://www.saferproducts.gov/PublicSearch",
        "quotes": [],
        "api": "https://www.saferproducts.gov/webapi/Cpsc.Cpsrms.Web.Api.svc/Incidents?$top=1&$format=json",
    },
}


def make_probe(name, cfg):
    def main():
        section(f"{name}: robots.txt for a review page")
        robots_allows(cfg["review_url"])
        print("Review page NOT fetched.")
        for url, kw in cfg["quotes"]:
            time.sleep(PAUSE)
            section(f"{name}: terms / docs text")
            quote_terms(url, kw, max_hits=2, width=160)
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
