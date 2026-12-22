# sources/trustpilot.py
import json, requests
from bs4 import BeautifulSoup
from core.base import BaseReviewSource, Review

class TrustpilotReviews(BaseReviewSource):
    name = "trustpilot"
    BASE = "https://www.trustpilot.com/review/{domain}?page={page}"

    def fetch(self, target, limit=100):
        got = 0
        for page in range(1, 50):
            url = self.BASE.format(domain=target, page=page)
            r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 pipeline/0.1"}, timeout=20)
            if r.status_code != 200:
                break
            soup = BeautifulSoup(r.text, "html.parser")
            tag = soup.find("script", id="__NEXT_DATA__")   # Trustpilot ships JSON here
            if not tag:
                break
            data = json.loads(tag.string)
            revs = (data["props"]["pageProps"].get("reviews") or [])
            if not revs:
                break
            for rv in revs:
                yield Review(
                    source=self.name, entity_id=target,
                    rating=rv.get("rating"),
                    text=rv.get("text") or "",
                    timestamp=(rv.get("dates") or {}).get("publishedDate"),
                    author=(rv.get("consumer") or {}).get("displayName"),
                    extra={"title": rv.get("title"),
                           "verified": rv.get("labels", {}).get("verification")},
                )
                got += 1
                if got >= limit:
                    return

if __name__ == "__main__":
    for rev in TrustpilotReviews().fetch("amazon.com", limit=3):
        print(rev.row())