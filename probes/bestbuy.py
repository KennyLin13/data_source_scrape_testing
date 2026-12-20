# probes/bestbuy.py
"""Best Buy Developer API (official). Docs list a Reviews API, but a wrapper
library says reviews were removed. Without a key we can only confirm the
endpoint answers and asks for one. Set BESTBUY_API_KEY to run the full test."""
import os, time
from probes.common import get, probe_unauth_api, section, dump, quote_terms, PAUSE

NAME = "bestbuy"
URL = "https://api.bestbuy.com/v1/reviews(sku=6418599)"


def main():
    section("Official docs: is a Reviews API documented?")
    quote_terms("https://bestbuyapis.github.io/api-documentation/", ["v1/reviews", "Reviews API"], 2, 120)
    quote_terms("https://bestbuyapis.github.io/api-documentation/", ["customerReviewAverage"], 1, 160)
    time.sleep(PAUSE)
    section("Reviews endpoint without a key")
    probe_unauth_api(URL, params={"format": "json"})
    time.sleep(PAUSE)
    key = os.environ.get("BESTBUY_API_KEY")
    section("Reviews endpoint with a key")
    if not key:
        print("SKIPPED: BESTBUY_API_KEY not set (sign up at developer.bestbuy.com)")
        return
    r = get(URL, params={"format": "json", "apiKey": key, "pageSize": 5})
    if r.ok:
        d = r.json()
        print("total:", d.get("total"))
        if d.get("reviews"):
            dump("Sample review (raw)", d["reviews"][0], 1500)
    else:
        print("body:", r.text[:300])


if __name__ == "__main__":
    main()
