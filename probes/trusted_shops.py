# probes/trusted_shops.py
"""Trusted Shops: European review platform for online shops (14k+ member shops
in the German sitemap alone). Its public REST API returns shop reviews with
separate DELIVERY / GOODS / SERVICE ratings, without a key."""
import random, re, time
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "trusted_shops"
API = "https://api.trustedshops.com/rest/public/v2/shops/{tsid}"
SITEMAP = "https://www.trustedshops.de/ts_sitemaps/profile.xml"


def summary(tsid):
    shop = get(API.format(tsid=tsid) + "/quality/reviews.json").json()["response"]["data"]["shop"]
    ri = shop["qualityIndicators"]["reviewIndicator"]
    return shop["name"], ri["totalReviewCount"], ri["activeReviewCount"], ri["overallMark"]


def main():
    section("robots.txt and platform terms (German)")
    robots_allows(API.format(tsid="X") + "/reviews.json")
    quote_terms("https://www.trustedshops.de/agb-onlineplattform/",
                ["Crawler", "Scrap", "Robot", "Data-Mining", "auslesen", "automatisiertes Erfassen"], 2, 160)
    time.sleep(PAUSE)

    section("Coverage: member shops in the public sitemap (trustedshops.de)")
    ids = sorted(set(re.findall(r"X[A-F0-9]{32}", get(SITEMAP).text)))
    print("member_shop_profiles:", len(ids))

    section("Sample 25 random shops")
    random.seed(7)
    rows = []
    for tsid in random.sample(ids, 25):
        time.sleep(1)
        name, total, last365, mark = summary(tsid)
        rows.append((total, last365, tsid, name))
        print(f"  {name[:35]:35} total={total} last_365d={last365} avg={mark}")
    totals = sorted(r[0] for r in rows)
    print(f"with_reviews={sum(t > 0 for t in totals)}/25 median_total={totals[12]} max={totals[-1]}")

    big = sorted(rows, reverse=True)[:2]
    with_text = []
    for total, last365, tsid, name in big:
        section(f"Reviews for {name} (total={total}, last 365 days={last365})")
        firsts = []
        for params in ({"page": 0, "size": 10}, {"page": 5, "size": 100},
                       {"startDate": "2023-01-01", "endDate": "2023-12-31"}):
            time.sleep(PAUSE)
            d = get(API.format(tsid=tsid) + "/reviews.json", params=params).json()["response"]
            revs = d["data"]["shop"]["reviews"]
            firsts.append(revs[0]["UID"] if revs else None)
            print(f"asked {params} -> server used {d['responseInfo']['parameters']} got={len(revs)}")
        print("same first review every time (parameters ignored):", len(set(firsts)) == 1)
        texts = [r for r in revs if r.get("comment", "").strip()]
        with_text += texts
        print(f"with_comment_text={len(texts)} of {len(revs)}")

    if with_text:
        r = with_text[0]
        dump("Sample review with text (trimmed)", {
            "date": r["creationDate"], "overall": r["mark"], "comment": r["comment"],
            "criteria": {c["type"]: c["mark"] for c in r.get("criteria", [])}}, 1500)


if __name__ == "__main__":
    main()
