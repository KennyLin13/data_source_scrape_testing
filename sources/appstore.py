# sources/appstore.py
import requests
from core.base import BaseReviewSource, Review

class AppStoreReviews(BaseReviewSource):
    name = "app_store"
    BASE = "https://itunes.apple.com/{cc}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"

    def fetch(self, target, limit=100, cc="us"):
        got = 0
        for page in range(1, 11):           # Apple caps ~10 pages/500 reviews
            url = self.BASE.format(cc=cc, page=page, app_id=target)
            r = requests.get(url, headers={"User-Agent": "pipeline/0.1"}, timeout=15)
            if r.status_code != 200:
                break
            entries = r.json().get("feed", {}).get("entry", [])
            if not entries or len(entries) < 2:
                break
            for e in entries:
                if "im:rating" not in e:      # first entry is app meta
                    continue
                yield Review(
                    source=self.name, entity_id=str(target),
                    rating=float(e["im:rating"]["label"]),
                    text=e["content"]["label"],
                    timestamp=e["updated"]["label"],
                    author=e["author"]["name"]["label"],
                    extra={"title": e["title"]["label"],
                           "version": e.get("im:version", {}).get("label")},
                )
                got += 1
                if got >= limit:
                    return

if __name__ == "__main__":
    # 310633997 = WhatsApp
    for rev in AppStoreReviews().fetch("310633997", limit=3):
        print(rev.row())