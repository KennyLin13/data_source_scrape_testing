# probes/google_play.py
"""Google Play via the unofficial google-play-scraper library.
Claim to verify: deep pagination with continuation tokens (real backfill)."""
import time
from google_play_scraper import reviews, Sort
from probes.common import section, dump, PAUSE

NAME = "google_play"
APP = "com.whatsapp"


def main():
    section(f"Pagination depth test: 5 pages x 200 for {APP}")
    token, total, oldest = None, 0, None
    for i in range(5):
        batch, token = reviews(APP, lang="en", country="us", sort=Sort.NEWEST,
                               count=200, continuation_token=token)
        total += len(batch)
        if batch:
            oldest = batch[-1]["at"]
        print(f"page={i+1} got={len(batch)} running_total={total} "
              f"oldest_so_far={oldest} more={token is not None}")
        if not batch or token is None:
            break
        time.sleep(PAUSE)

    section("Other categories (coverage check: bank, airline, retailer)")
    for app in ("com.chase.sig.android", "com.delta.mobile.android", "com.walmart.android"):
        batch, _ = reviews(app, lang="en", country="us", sort=Sort.NEWEST, count=3)
        print(f"{app}: got={len(batch)} first={batch[0]['content'][:80]!r}" if batch else f"{app}: none")
        time.sleep(PAUSE)
        last = batch

    if last:
        dump("Sample review (raw)", last[0], 1500)


if __name__ == "__main__":
    main()
