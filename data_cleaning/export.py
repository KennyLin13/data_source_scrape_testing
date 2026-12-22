"""Writes the reviews to use for training: English, at least MIN_WORDS words,
no repeated texts, and equal numbers of negative, neutral and positive."""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from data_cleaning.text import fingerprint

MIN_WORDS = 3
QUERY = """
    SELECT s.name AS source, b.name AS business, b.category, r.review_type, r.rating, r.title, r.body, r.external_id
    FROM reviews r JOIN businesses b USING (business_id) JOIN sources s USING (source_id)
    WHERE r.language = 'en'"""


def label(rating):
    return "negative" if rating <= 2 else "neutral" if rating == 3 else "positive"


def stable_number(*parts) -> int:
    """Looks random but is always the same for the same input."""
    return int(hashlib.sha256("|".join(parts).encode()).hexdigest()[:12], 16)


def choose(rows, size):
    """Take `size` rows, going round the businesses so big ones don't dominate."""
    queues = defaultdict(list)
    for row in sorted(rows, key=lambda r: stable_number(r["source"], r["external_id"])):
        queues[row["source"], row["business"]].append(row)
    chosen = []
    for turn in range(max(map(len, queues.values()), default=0)):
        chosen += [queue[turn] for _, queue in sorted(queues.items()) if turn < len(queue)]
    return chosen[:size]


def export(db, path) -> Counter:
    by_label, texts = defaultdict(list), set()
    for row in db.execute(QUERY + " ORDER BY r.reviewed_at, r.review_id"):
        key = fingerprint(row["body"])
        if len(row["body"].split()) >= MIN_WORDS and key not in texts:
            texts.add(key)
            by_label[label(row["rating"])].append(dict(row))
    size = min((len(by_label[name]) for name in ("negative", "neutral", "positive")))

    counts = Counter()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for name in ("negative", "neutral", "positive"):
            for row in choose(by_label[name], size):
                part = stable_number("split", fingerprint(row["body"])) % 10
                split = "test" if part == 0 else "validation" if part == 1 else "train"
                counts[split, name] += 1
                f.write(json.dumps({"text": row["body"], "label": name, "split": split, **{
                    k: row[k] for k in ("title", "rating", "source", "business", "category", "review_type")}},
                    ensure_ascii=False) + "\n")
    return counts
