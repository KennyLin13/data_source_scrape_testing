# probes/okendo.py
"""Okendo: review platform used by thousands of Shopify consumer brands.
Its Storefront REST API (api.okendo.io/v1/stores/{store_id}) is the published
interface the on-site widgets use; it answers without a key. Okendo's end-user
terms allow automated access only "through our currently available, published
interfaces that are provided by Okendo", and ban scraping without Okendo's
written consent."""
import re, time
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "okendo"
API = "https://api.okendo.io/v1/stores/{sid}"
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"

# Store IDs found on each brand's public homepage on 2026-12-19 (see find_store_id).
STORES = {
    "Skims (apparel)": "2d5f0f02-fdee-4a3d-8b6c-e3922b07c7c9",
    "Rhode (skincare)": "c1425370-2bd7-4f51-9691-b5e1139324d4",
    "Purdy & Figg (home cleaning)": "f5a962cb-2c86-4987-972a-037d29deb2eb",
    "Manly Bands (jewelry)": "de9e3aaf-f3d4-4008-b02a-fbc4b56856d5",
    "Osea (skincare)": "2436f702-5490-40a5-b724-024af7e5953c",
    "Tula (skincare)": "7e01b438-4182-41a3-b642-09a4aadb8a07",
}


def find_store_id(homepage):
    """Discovery: read one public homepage (robots permitting) and return the
    first UUID on it that Okendo's API recognises."""
    if robots_allows(homepage) is False:
        return None
    html = get(homepage).text
    if "okendo" not in html.lower():
        return None
    for cand in dict.fromkeys(re.findall(UUID, html)):
        time.sleep(0.5)
        r = get(API.format(sid=cand) + "/review_aggregate")
        if r.ok and "reviewAggregate" in r.text:
            return cand
    return None


def main():
    section("Terms and docs")
    quote_terms("https://okendo.io/legal-end-users/", ["currently available, published interfaces"], 1, 200)
    quote_terms("https://docs.okendo.io/on-site/storefront-rest-api", ["No authentication"], 1, 150)
    robots_allows(API.format(sid="x") + "/reviews")
    time.sleep(PAUSE)

    section("Discovery: find a store ID from a brand homepage")
    print("rhodeskin.com ->", find_store_id("https://www.rhodeskin.com/"))
    time.sleep(PAUSE)

    section("Review counts per brand (review_aggregate, no key)")
    for brand, sid in STORES.items():
        a = get(API.format(sid=sid) + "/review_aggregate").json().get("reviewAggregate", {})
        print(f"  {brand:30} reviews={a.get('ratingAndReviewCount')}")
        time.sleep(1)

    sid = STORES["Rhode (skincare)"]
    section("Pagination depth (Rhode): 5 pages x 100 via nextUrl")
    url, seen, texts = f"/stores/{sid}/reviews?limit=100&orderBy=date%20desc", set(), 0
    for i in range(5):
        d = get("https://api.okendo.io/v1" + url).json()
        revs = d.get("reviews", [])
        seen |= {r["reviewId"] for r in revs}
        texts += sum(1 for r in revs if (r.get("body") or "").strip())
        print(f"page={i+1} got={len(revs)} oldest={revs[-1]['dateCreated'] if revs else None}")
        url = d.get("nextUrl")
        if not url:
            break
        time.sleep(1)
    print(f"unique={len(seen)} with_text={texts}")
    sample = revs[0] if revs else None
    time.sleep(1)

    section("History: oldest reviews (orderBy=date asc)")
    d = get(API.format(sid=sid) + "/reviews", params={"limit": 3, "orderBy": "date asc"}).json()
    print("oldest:", [r["dateCreated"] for r in d.get("reviews", [])])

    if sample:
        dump("Sample review (trimmed)", {k: sample.get(k) for k in (
            "rating", "title", "body", "dateCreated", "productId", "productName", "isRecommended",
            "isIncentivized", "helpfulCount", "languageCode", "reviewer")}, 1500)


if __name__ == "__main__":
    main()
