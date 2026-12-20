# probes/steam.py
"""Steam official reviews API (IUserReviewsService/GetAppReviews).
Docs: https://partner.steamgames.com/doc/store/getreviews
Claims to verify: public, no key, cursor pagination; old appreviews URL retired."""
import time
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "steam"
APP = 730  # Counter-Strike 2 (Dota 2 / 570 oddly returned only 2 reviews on 2026-12-19)
NEW = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"
OLD = f"https://store.steampowered.com/appreviews/{APP}?json=1"


def main():
    section("robots.txt and Steam Web API terms")
    robots_allows(NEW)
    quote_terms("https://steamcommunity.com/dev/apiterms", ["presenting the Steam Data", "100,000"], 2, 160)
    time.sleep(PAUSE)

    section("Legacy endpoint (documented as replaced)")
    r = get(OLD, allow_redirects=False)
    print("redirects_to:", r.headers.get("location"))
    time.sleep(PAUSE)

    section("Current endpoint: 3 pages with cursor")
    cursor, seen = "*", set()
    for i in range(3):
        r = get(NEW, params={"appid": APP, "num_per_page": 20, "filter": "recent",
                             "language": "english", "cursor": cursor})
        data = r.json().get("response", {})
        revs = data.get("reviews", [])
        if i == 0:
            print("query_summary:", data.get("query_summary"))
        new_ids = {x["recommendationid"] for x in revs} - seen
        seen |= new_ids
        print(f"page={i+1} got={len(revs)} new_unique={len(new_ids)} next_cursor={data.get('cursor')!r}")
        cursor = data.get("cursor")
        if not cursor or not revs:
            break
        time.sleep(PAUSE)
    if revs:
        dump("Sample review (raw)", revs[0], 1500)


if __name__ == "__main__":
    main()
