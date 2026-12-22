"""Raw files -> clean reviews -> database. Safe to run again at any time: it
rereads all raw files and gives the same result."""
import csv
import json
import tomllib
from collections import Counter
from pathlib import Path

from data_cleaning import text
from data_cleaning.mappers import MAPPERS
from database import db as database

MIN_WORDS_FOR_DUPLICATE = 5   # "Love it!" from two people is not a copy


def read_raw(raw_folder):
    """Every raw record, oldest run first. Yields None for an unreadable line."""
    for path in sorted(Path(raw_folder).glob("*/*/*.jsonl")):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError:
                    yield None


def clean(raw) -> dict:
    """Clean one mapped review. Problems are listed under 'reject'."""
    body, title = text.clean_text(raw["body"]), text.clean_text(raw["title"])
    if not text.has_words(body):
        body, title = title, ""   # some people write everything in the title
    reviewed_at = text.clean_date(raw["reviewed_at"])
    review = {
        "external_id": str(raw["external_id"]), "review_type": raw["review_type"],
        "product_external_id": raw["product_external_id"], "product_name": text.clean_text(raw["product_name"]) or None,
        "rating": text.clean_rating(raw["rating"]), "title": title or None, "body": body,
        "language": text.language_of(body, raw["language"]),
        "reviewed_at": reviewed_at, "updated_at": text.clean_date(raw["updated_at"]) or reviewed_at,
        "is_verified": raw["is_verified"], "is_incentivized": raw["is_incentivized"],
    }
    review["reject"] = ("no text" if not text.has_words(body) else "bad rating" if review["rating"] is None
                        else "bad date" if reviewed_at is None else "spam" if text.is_spam(f"{title} {body}") else None)
    return review


def clean_all(records):
    """Returns (good reviews, rejected reviews, records read)."""
    latest, rejected, read = {}, [], 0
    for record in records:
        read += 1
        if record is None:
            rejected.append({"source": "?", "business": "?", "external_id": "?", "reject": "unreadable line"})
            continue
        for raw in MAPPERS[record["source"]](record["payload"]):
            review = {"source": record["source"], "business": record["target"],
                      "fetched_at": text.clean_date(record["fetched_at"]), **clean(raw)}
            key = (review["source"], review["business"], review["external_id"])
            older = latest.get(key)
            if older and (older["updated_at"] or "") > (review["updated_at"] or ""):
                older, review = review, older
            if older:
                rejected.append({**older, "reject": "older version"})
            latest[key] = review

    good, texts = [], set()
    for review in sorted(latest.values(), key=lambda r: (r["reviewed_at"] or "", r["external_id"])):
        copy_key = (review["source"], review["business"], text.fingerprint(review["body"]))
        if not review["reject"] and len(review["body"].split()) >= MIN_WORDS_FOR_DUPLICATE:
            if copy_key in texts:
                review["reject"] = "duplicate text"
            texts.add(copy_key)
        (rejected if review["reject"] else good).append(review)
    return good, rejected, read


def remove_unlisted(db, categories):
    """Forget businesses that were taken out of the config file."""
    for row in db.execute("SELECT business_id, b.name, s.name AS source FROM businesses b JOIN sources s USING (source_id)"
                          ).fetchall():
        if row["name"] not in categories.get(row["source"], {}):
            for table in ("reviews", "products", "collection_runs", "businesses"):
                db.execute(f"DELETE FROM {table} WHERE business_id = ?", (row["business_id"],))


def load(db, good, rejected, runs, categories):
    """Write everything in one transaction: all of it is saved, or none of it."""
    businesses, products = {}, {}

    def business_id(source, name):
        if (source, name) not in businesses:
            source_id = database.get_or_create(db, "sources", "source_id", {"name": source})
            category = categories[source][name].get("category", "unknown")
            businesses[source, name] = database.get_or_create(
                db, "businesses", "business_id", {"source_id": source_id, "name": name}, {"category": category})
        return businesses[source, name]

    def product_id(business, external_id, name):
        if not external_id:
            return None
        key = (business, str(external_id))
        if key not in products:
            products[key] = database.get_or_create(
                db, "products", "product_id", {"business_id": business, "external_id": key[1]}, {"name": name})
        return products[key]

    with db:
        remove_unlisted(db, categories)
        rows = []
        for r in good:
            business = business_id(r["source"], r["business"])
            row = {k: v for k, v in r.items() if k not in
                   ("source", "business", "product_external_id", "product_name", "reject")}
            rows.append({**row, "business_id": business,
                         "product_id": product_id(business, r["product_external_id"], r["product_name"])})
        database.upsert(db, "reviews", rows, ("business_id", "external_id"))
        # A review loaded earlier can turn out to be a copy, or lose its text in an edit.
        db.executemany("DELETE FROM reviews WHERE business_id = ? AND external_id = ?",
                       [(business_id(r["source"], r["business"]), r["external_id"]) for r in rejected
                        if r["reject"] not in ("older version", "unreadable line")])
        database.upsert(db, "collection_runs", [
            {"run_id": r["run_id"], "business_id": business_id(r["source"], r["target"]), "view": r["view"],
             "pages": r["pages"], "new_records": r["new_records"],
             "stopped_because": r["stopped_because"] or None, "error": r["error"] or None}
            for r in runs], ("run_id", "business_id", "view"))


def run(raw_folder, config_path, db_path, rejected_path):
    categories = tomllib.loads(Path(config_path).read_text(encoding="utf-8"))["businesses"]
    listed = lambda r: r["target"] in categories.get(r["source"], {})
    good, rejected, read = clean_all(r for r in read_raw(raw_folder) if r is None or listed(r))
    runs_file = Path(raw_folder) / "runs.jsonl"
    runs = [json.loads(line) for line in runs_file.read_text().splitlines()] if runs_file.exists() else []
    db = database.connect(db_path)
    load(db, good, rejected, [r for r in runs if listed(r)], categories)
    db.close()

    # Which reviews were left out and why (no review text).
    Path(rejected_path).parent.mkdir(parents=True, exist_ok=True)
    with open(rejected_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, ["source", "business", "external_id", "reject"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rejected)
    return {"raw records": read, "clean reviews": len(good),
            "left out": dict(Counter(r["reject"] for r in rejected).most_common())}
