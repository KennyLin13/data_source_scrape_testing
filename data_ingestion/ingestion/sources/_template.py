"""Copy this file to <source_name>.py, fill in the three functions, and add a
job to config/ingestion.toml. Nothing else needs to change.
(The leading underscore keeps this template from being loaded.)"""
from ingestion.registry import register
from ingestion.source import BaseSource, LayoutChanged, RawRecord, Request


@register
class TemplateSource(BaseSource):
    name = "template"
    newest_first = False   # set True only if the source returns newest reviews first

    def first_request(self, target):
        return Request("https://api.example.com/reviews", params={"store": target, "page": 1})

    def parse_records(self, response, target):
        data = response.json()
        if "reviews" not in data:
            raise LayoutChanged("no 'reviews' in response")
        return [RawRecord(str(r["id"]), r) for r in data["reviews"]]

    def next_request(self, response, request, target):
        if not response.json()["reviews"]:
            return None
        return Request(request.url, {**request.params, "page": request.params["page"] + 1})
