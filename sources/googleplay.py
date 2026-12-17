# sources/googleplay.py
from google_play_scraper import reviews, Sort
from core.base import BaseReviewSource, Review

class GooglePlayReviews(BaseReviewSource):
    name = "google_play"

    def fetch(self, target, limit=100, lang="en", country="us"):
        token, got = None, 0
        while got < limit:
            batch, token = reviews(
                target, lang=lang, country=country,
                sort=Sort.NEWEST, count=min(200, limit - got),
                continuation_token=token,
            )
            if not batch:
                break
            for r in batch:
                yield Review(
                    source=self.name, entity_id=target,
                    rating=r.get("score"), text=r.get("content") or "",
                    timestamp=str(r.get("at")), author=r.get("userName"),
                    extra={"thumbsUp": r.get("thumbsUpCount"),
                           "appVersion": r.get("reviewCreatedVersion")},
                )
                got += 1
            if token is None:
                break

if __name__ == "__main__":
    for rev in GooglePlayReviews().fetch("com.whatsapp", limit=3):
        print(rev.row())