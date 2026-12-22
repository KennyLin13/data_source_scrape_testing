"""Okendo: reviews of Shopify consumer brands.

Targets are the store names listed under options.stores, which maps each name
to the brand's Okendo store ID (found in the source of its public homepage)."""
from ingestion.registry import register
from ingestion.source import BaseSource, LayoutChanged, RawRecord, Request

API = "https://api.okendo.io/v1"


@register
class OkendoSource(BaseSource):
    name = "okendo"
    newest_first = True

    def first_request(self, target):
        store_id = self.options.get("stores", {}).get(target)
        if not store_id:
            raise ValueError(f"no Okendo store ID for {target!r} in options.stores")
        return Request(f"{API}/stores/{store_id}/reviews", {"limit": 100, "orderBy": "date desc"})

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
