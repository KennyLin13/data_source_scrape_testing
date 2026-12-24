# probes/mangrove.py
"""Mangrove (Open Reviews Association): open star reviews of restaurants, cafes,
shops, hotels and other places, written in several map apps. Public API, no key.
robots.txt asks for 10 seconds between requests."""
import collections, datetime, re, statistics, time
from urllib.parse import parse_qs, unquote, urlparse
from langdetect import DetectorFactory, detect
from langdetect.lang_detect_exception import LangDetectException
from probes.common import get, section, dump, robots_allows, quote_terms

NAME = "mangrove"
API = "https://api.mangrove.reviews/reviews"
CHAINS = {
    "restaurants and cafes": ["mcdonald", "burger king", "starbucks", "subway", "kfc", "taco bell", "wendy", "chick-fil-a", "tim hortons",
                              "domino", "pizza hut", "five guys", "chipotle", "dunkin", "nando", "costa coffee", "pret a manger", "greggs",
                              "dairy queen", "in-n-out", "whataburger", "culver", "jersey mike", "jimmy john", "popeyes", "panera"],
    "shops": ["lidl", "aldi", "tesco", "sainsbury", "ikea", "walmart", "target", "costco", "best buy", "home depot", "walgreens", "cvs",
              "7-eleven", "carrefour", "albert heijn", "coop", "decathlon", "h&m", "dollar general", "whole foods", "trader joe", "asda",
              "morrisons", "waitrose", "boots", "rewe", "edeka", "kroger"],
    "hotels": ["hilton", "marriott", "ibis", "holiday inn", "premier inn", "best western", "novotel", "radisson", "hyatt", "motel 6",
               "hampton inn", "mercure", "travelodge", "hostel", "hotel"],
}


def language(text):
    try:
        return detect(text)
    except LangDetectException:
        return "?"


def main():
    DetectorFactory.seed = 0
    section("robots.txt and licence")
    robots_allows(API)
    quote_terms("https://mangrove.reviews/terms", ["even commercially"], 1, 200)

    section("All reviews with text")
    rows, offset = [], 0
    while True:
        time.sleep(10)
        page = get(API, params={"opinionated": "true", "limit": 1000, "offset": offset}).json()["reviews"]
        rows += page
        offset += 1000
        if len(page) < 1000 or offset >= 30000:
            break
    good = [r for r in rows if (r["payload"].get("opinion") or "").strip() and r["payload"].get("rating") is not None
            and r["payload"].get("action") not in ("delete", "report_abuse")
            and not (r["payload"].get("metadata") or {}).get("is_generated")]
    english = [r for r in good if language(r["payload"]["opinion"]) == "en"]
    day = lambda r: datetime.datetime.fromtimestamp(r["payload"]["iat"], datetime.timezone.utc).date()
    print(f"with_text={len(rows)} with_stars_and_text={len(good)} english={len(english)} newest={max(map(day, rows))}")
    year_ago = max(map(day, rows)) - datetime.timedelta(365)
    print("english, last 12 months:", sum(day(r) > year_ago for r in english))
    print("english stars:", dict(sorted(collections.Counter(round(r["payload"]["rating"] / 25 + 1) for r in english).items())))
    print("english median words:", statistics.median(len(r["payload"]["opinion"].split()) for r in english))
    print("licence stated in the review:", collections.Counter((r["payload"].get("metadata") or {}).get("license", "none (site licence)") for r in english))

    section("Quality: who writes them, and where")
    writers = collections.Counter(r["kid"] for r in english)
    print(f"reviewers={len(writers)} share_of_10_most_active={sum(n for _, n in writers.most_common(10)) / len(english):.0%}")
    print("apps:", collections.Counter((r["payload"].get("metadata") or {}).get("client_id") for r in english).most_common(6))
    repeated = collections.Counter(r["payload"]["opinion"].strip() for r in english)
    print("reviews whose text appears more than once:", sum(n for n in repeated.values() if n > 1))

    section("Well-known chains (English reviews)")
    names = [parse_qs(urlparse(unquote(r["payload"]["sub"])).query).get("q", [""])[0].lower() for r in english]
    for group, chains in CHAINS.items():
        found = {c: sum(bool(re.search(rf"\b{re.escape(c)}", n)) for n in names) for c in chains}
        print(f"  {group}: {sum(found.values())}", {c: n for c, n in sorted(found.items(), key=lambda x: -x[1]) if n}, flush=True)

    r = next(r for r in english if "starbucks" in unquote(r["payload"]["sub"]).lower())
    dump("Sample review (no reviewer fields)", {k: r["payload"].get(k) for k in ("iat", "sub", "rating", "opinion")}, 900)


if __name__ == "__main__":
    main()
