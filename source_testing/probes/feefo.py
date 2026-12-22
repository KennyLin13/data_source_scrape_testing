# probes/feefo.py
"""Feefo: UK review platform. Merchants collect *verified-buyer* reviews with
separate product and service ratings. Feefo's help centre documents plain
GET calls to api.feefo.com with only a merchant_identifier (no key)."""
import random, re, time
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "feefo"
API = "https://api.feefo.com/api/20"
MERCHANTS = {"cotswold-outdoor": "outdoor clothing retailer (products)",
             "simply-business": "business insurance (service)"}


def main():
    section("Documentation: are unauthenticated GET calls documented?")
    quote_terms("https://help.feefo.com/knowledge-base/api-integration", ["merchant_identifier="], 2, 140)
    robots_allows(f"{API}/reviews/all")
    time.sleep(PAUSE)

    for m, kind in MERCHANTS.items():
        section(f"Summary: {m} ({kind})")
        d = get(f"{API}/reviews/summary/all", params={"merchant_identifier": m}).json()
        rt = d.get("rating", {})
        print("total_reviews:", d.get("meta", {}).get("count"), "avg:", rt.get("rating"),
              "| service ratings:", rt.get("service", {}).get("count"),
              "| product ratings:", rt.get("product", {}).get("count"))
        time.sleep(PAUSE)

    section("Product reviews (with SKU) - page 1 and page 50")
    for page in (1, 50):
        d = get(f"{API}/reviews/product", params={"merchant_identifier": "cotswold-outdoor",
                                                  "page_size": 20, "page": page}).json()
        revs = d.get("reviews", [])
        prods = [p for r in revs for p in r.get("products", [])]
        with_text = [p for p in prods if p.get("review")]
        print(f"page={page} got={len(revs)} total={d.get('summary', {}).get('meta', {}).get('count')} "
              f"product_ratings={len(prods)} with_text={len(with_text)}")
        time.sleep(PAUSE)
    p = with_text[0] if with_text else (prods[0] if prods else {})
    dump("Sample product review (trimmed)", {
        "product_title": p.get("product", {}).get("title"), "sku": p.get("product", {}).get("sku"),
        "rating": p.get("rating", {}).get("rating"), "review": p.get("review"),
        "created_at": p.get("created_at"), "verified": p.get("feedbackVerificationState")}, 1500)

    section("Service reviews - insurance merchant")
    d = get(f"{API}/reviews/all", params={"merchant_identifier": "simply-business", "page_size": 3}).json()
    for r in d.get("reviews", [])[:3]:
        s = r.get("service", {})
        print(f"- rating={s.get('rating', {}).get('rating')} date={s.get('created_at')} text={str(s.get('review'))[:120]!r}")
    time.sleep(PAUSE)

    section("Coverage: sample 20 merchants from Feefo's public sitemap")
    xml = get("https://www.feefo.com/consumer-sitemap.xml").text
    ids = sorted(set(re.findall(r"<loc>https://www.feefo.com/en-GB/reviews/([^/<]+)</loc>", xml)))
    print("merchants_in_sitemap:", len(ids))
    random.seed(42)
    active, counts = 0, []
    for m in random.sample(ids, 20):
        time.sleep(1)
        d = get(f"{API}/reviews/summary/all", params={"merchant_identifier": m}).json()
        n = d.get("meta", {}).get("count")
        if n is not None:
            active += 1
            counts.append(n)
        print(f"  {m}: {n if n is not None else d.get('message', '')[:60]}")
    print(f"active={active}/20 review_counts={sorted(counts)}")


if __name__ == "__main__":
    main()
