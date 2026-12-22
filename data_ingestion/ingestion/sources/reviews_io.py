"""REVIEWS.io: reviews of a company's service (delivery, support, billing...).

Businesses are REVIEWS.io store keys. The API docs say type=store_review works
without an API key. Their terms forbid collecting information about people
without consent, so only the fields below are kept: no names, user IDs or photos."""
from ingestion.registry import register
from ingestion.source import BaseSource, LayoutChanged, RawRecord, Request

KEEP = ("id", "type", "rating", "title", "comments", "date_created", "helpful_count", "verified")


@register
class ReviewsIoSource(BaseSource):
    name = "reviews_io"
    newest_first = True

    def first_request(self, target):
        return Request("https://api.reviews.io/reviews",
                       {"store": target, "type": "store_review", "per_page": 100, "page": 1})

    def parse_records(self, response, target):
        data = response.json()
        if "reviews" not in data:
            raise LayoutChanged("no 'reviews' in REVIEWS.io response")
        return [RawRecord(r["id"], {k: r.get(k) for k in KEEP}) for r in data["reviews"]]

    def next_request(self, response, request, target):
        if len(response.json()["reviews"]) < request.params["per_page"]:
            return None
        return Request(request.url, {**request.params, "page": request.params["page"] + 1})
