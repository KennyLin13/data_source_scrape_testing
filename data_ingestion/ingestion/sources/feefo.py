"""Feefo: verified-buyer reviews of products and services.

Businesses are Feefo merchant identifiers. Each record is one customer's
feedback, which can hold a service review and several product reviews.
options.since_period: "year" or "all".
options.ratings: such as [1, 2, 3], to collect only those star ratings.

Feefo's API docs say to contact them before using this API to batch-retrieve
and self-host reviews."""
import re

from ingestion.registry import register
from ingestion.source import BaseSource, LayoutChanged, RawRecord, Request


@register
class FeefoSource(BaseSource):
    name = "feefo"
    # Sorted by update date, only roughly: entries can be ~75 places out of
    # order, which is why pages are the maximum size of 100.
    newest_first = True

    def __init__(self, options=None, businesses=None):
        super().__init__(options, businesses)
        self.ratings = self.options.get("ratings", [])
        if self.ratings:
            self.view = "low_rated"
            self.newest_first = False   # newest first only within each rating

    def first_request(self, target):
        return Request("https://api.feefo.com/api/20/reviews/all", {
            "merchant_identifier": target,
            # Feefo itself defaults to the last year; "all" is the full history.
            "since_period": self.options.get("since_period", "year"),
            "page_size": 100,
            "page": 1,
            **({"rating": self.ratings[0]} if self.ratings else {}),
        })

    def parse_records(self, response, target):
        data = response.json()
        if "reviews" not in data:
            raise LayoutChanged("no 'reviews' in Feefo response")
        return [RawRecord(self._record_id(r), r) for r in data["reviews"]]

    @staticmethod
    def _record_id(review):
        """Feedback ID plus update date, so an edited review is collected again."""
        match = re.search(r"/reviews/[^/]+/([0-9a-f]+)/", review.get("url", ""))
        if not match or not review.get("last_updated_date"):
            raise LayoutChanged("Feefo review without an ID or update date")
        return f"{match[1]}@{review['last_updated_date']}"

    def next_request(self, response, request, target):
        page = request.params["page"]
        if page < response.json()["summary"]["meta"]["pages"]:
            return Request(request.url, {**request.params, "page": page + 1})
        # This rating is finished: move on to the next one, if any.
        remaining = [r for r in self.ratings if r > request.params["rating"]]
        return Request(request.url, {**request.params, "page": 1, "rating": min(remaining)}) if remaining else None
