"""Okendo: reviews of Shopify consumer brands.

Each business needs a store_id, found in the source of the brand's homepage.
options.start_rating: leave out for newest first, or give 1, 2 or 3 to read
from that star rating upwards."""
import json

from ingestion.registry import register
from ingestion.source import BaseSource, LayoutChanged, RawRecord, Request

API = "https://api.okendo.io/v1"


@register
class OkendoSource(BaseSource):
    name = "okendo"

    def __init__(self, options=None, businesses=None):
        super().__init__(options, businesses)
        self.start_rating = self.options.get("start_rating")
        self.newest_first = self.start_rating is None
        if self.start_rating:
            self.view = f"from_{self.start_rating}_star"

    def first_request(self, target):
        store_id = self.businesses[target]["store_id"]
        params = {"limit": 100, "orderBy": "date desc" if self.newest_first else "rating asc"}
        if self.start_rating:
            # The API's own "continue after here" marker. Half a star below, because
            # the exact rating would start somewhere in the middle of its reviews.
            marker = {"rating": self.start_rating - 0.5, "reviewId": "0", "subscriberId": store_id}
            params["lastEvaluated"] = json.dumps(marker)
        return Request(f"{API}/stores/{store_id}/reviews", params)

    def parse_records(self, response, target):
        data = response.json()
        if "reviews" not in data:
            raise LayoutChanged("no 'reviews' in Okendo response")
        if not data["reviews"] and "lastEvaluated" not in response.url:
            # Okendo answers 200 with an empty list for a store ID that does not exist.
            raise ValueError(f"no reviews for {target!r}; is the store ID right?")
        return [RawRecord(r["reviewId"], r) for r in data["reviews"]]

    def next_request(self, response, request, target):
        following = response.json().get("nextUrl")
        return Request(API + following) if following else None
