"""Known bad input goes in, the right result must come out.
Run from the repo root: python -m unittest discover data_cleaning/tests -t ."""
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from data_cleaning import pipeline, report, text
from data_cleaning.export import export
from database import db as database

CATEGORIES = {"okendo": {"shop": {"category": "home"}}, "feefo": {"tours": {"category": "travel"}},
              "reviews_io": {"post": {"category": "delivery"}}}


def record(source, business, payload):
    return {"source": source, "target": business, "record_id": "x", "fetched_at": "2026-12-01T00:00:00+00:00",
            "payload": payload}


def okendo(id, body="This pan is really very good", rating=5, date="2026-01-01T00:00:00.000Z", **more):
    return record("okendo", "shop", {"reviewId": id, "body": body, "rating": rating, "title": "", "dateCreated": date,
                                     "productId": "p1", "productName": "Pan", "languageCode": "en",
                                     "reviewer": {"displayName": "Jane Secret", "isVerified": True}, **more})


def feefo(updated, review):
    return record("feefo", "tours", {"last_updated_date": updated, "locale": "en_GB",
        "customer": {"display_name": "Jane Secret"},
        "service": {"id": "s1", "rating": {"rating": 4}, "review": review, "created_at": "2026-01-01T00:00:00Z"},
        "products": [{"id": "p1", "rating": {"rating": 2}, "review": "The boat was late and cold", "created_at":
                      "2026-01-01T00:00:00Z", "product": {"sku": "B1", "title": "Boat"}}]})


class Values(unittest.TestCase):
    def test_text(self):
        for dirty, clean in {
            "  Good\n\n value\u200b ": "Good value",
            "Nice<br/>pan &amp;amp; lid": "Nice pan & lid",
            "I <3 it, size < 5": "I <3 it, size < 5",
            "Itâ€™s great": "It’s great",
            "donâ€™t 👍 cafÃ© â€œokâ€": "don’t 👍 café “ok”",
            "Très bon château": "Très bon château",
            "phishing@paypal": "[email]",
            "Cafe\u0301 👍🏽": "Café 👍🏽",
            "write jo.b@mail.co.uk or +44 (0)20 7946 0958": "write [email] or [number]",
            "see https://x.co/a now": "see [url] now",
            "cost $1,200.50 in 2024, 10/10": "cost $1,200.50 in 2024, 10/10",
            None: "",
        }.items():
            self.assertEqual(text.clean_text(dirty), clean)

    def test_rating(self):
        self.assertEqual([text.clean_rating(v) for v in (5, "4", 3.0, 0, 6, 4.5, "bad", None)],
                         [5, 4, 3, None, None, None, None, None])

    def test_date(self):
        self.assertEqual(text.clean_date("2026-01-01T01:30:00+02:00"), "2025-12-31T23:30:00Z")
        self.assertEqual(text.clean_date("2026-12-13 20:06:44"), "2026-12-13T20:06:44Z")
        for bad in ("2999-01-01", "13/40/2020", "", None):
            self.assertIsNone(text.clean_date(bad))

    def test_language(self):
        self.assertEqual(text.language_of("The delivery was late and I am not happy with it"), "en")
        self.assertEqual(text.language_of("La livraison était en retard et le produit est cassé, très déçu"), "fr")
        self.assertEqual(text.language_of("Love it!"), "en")


    def test_spam(self):
        for advert in ("Lost crypto? Contact Sup*reme*asset7*@*gmail.*com", "H A C K E R recommend, he got my wallet back",
                       "I invested with a broker and could not withdraw, then a recovery expert helped",
                       "𝚃𝚑𝚎 𝚛𝚎𝚌𝚘𝚟𝚎𝚛𝚢 𝚝𝚎𝚊𝚖 is brilliant"):
            self.assertTrue(text.is_spam(advert), advert)
        for real in ("Total scam, avoid! Not refunded", "PayPal won't let me recover my account", "Paid by credit card, great",
                     "They blocked my card and hurt my credit score, I would not recommend"):
            self.assertFalse(text.is_spam(real), real)


class Cleaning(unittest.TestCase):
    def reasons(self, *records):
        good, rejected, _ = pipeline.clean_all(records)
        return [r["external_id"] for r in good], [(r["external_id"], r["reject"]) for r in rejected]

    def test_bad_rows_are_left_out_with_a_reason(self):
        good, rejected = self.reasons(okendo("ok"), okendo("a", body=" 👍 "), okendo("b", "Different text here", rating=9),
                                      okendo("c", "Another text here", date="soon"), None,
                                      okendo("d", "No further comments were provided"))
        self.assertEqual(good, ["ok"])
        self.assertCountEqual(rejected, [("a", "no text"), ("d", "no text"), ("b", "bad rating"), ("c", "bad date"), ("?", "unreadable line")])

    def test_copies(self):
        good, rejected = self.reasons(okendo("late", date="2026-02-01T00:00:00Z"), okendo("early"),
                                      okendo("shout", "THIS PAN is really, very good!!", date="2026-03-01T00:00:00Z"),
                                      okendo("s1", "Love it!"), okendo("s2", "Love it!"))
        self.assertCountEqual(good, ["early", "s1", "s2"])   # short praise is not a copy
        self.assertCountEqual(rejected, [("late", "duplicate text"), ("shout", "duplicate text")])

    def test_feefo_entry_is_split_and_newest_version_wins(self):
        good, _, _ = pipeline.clean_all([feefo("2026-03-01T00:00:00Z", "Edited: good trip"),
                                         feefo("2026-02-01T00:00:00Z", "Good trip")])
        self.assertEqual({r["review_type"]: (r["rating"], r["body"]) for r in good},
                         {"service": (4, "Edited: good trip"), "product": (2, "The boat was late and cold")})


class Database(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.db = database.connect(Path(self.folder.name) / "test.db")
        self.addCleanup(self.db.close)

    def load(self, *records):
        good, rejected, _ = pipeline.clean_all(records)
        pipeline.load(self.db, good, rejected, [], CATEGORIES)

    def count(self, table):
        return self.db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def test_loading_twice_changes_nothing(self):
        records = [okendo("a"), okendo("b", "Lid broke after one week", 1), feefo("2026-02-01T00:00:00Z", "Good trip")]
        self.load(*records)
        before = list(map(tuple, self.db.execute("SELECT * FROM reviews")))
        self.load(*records)
        self.assertEqual(before, list(map(tuple, self.db.execute("SELECT * FROM reviews"))))
        self.assertEqual((self.count("reviews"), self.count("products"), self.count("businesses")), (4, 2, 2))
        self.assertFalse(any(report.run_checks(self.db).values()))

    def test_edit_updates_the_stored_review(self):
        self.load(feefo("2026-02-01T00:00:00Z", "Good trip"))
        self.load(feefo("2026-02-01T00:00:00Z", "Good trip"), feefo("2026-03-01T00:00:00Z", "Bad trip after all"))
        self.assertEqual(self.db.execute("SELECT body FROM reviews WHERE external_id = 'service:s1'").fetchone()[0],
                         "Bad trip after all")

    def test_business_taken_out_of_the_config_is_removed(self):
        self.load(okendo("a"), feefo("2026-02-01T00:00:00Z", "Good trip"))
        pipeline.load(self.db, [], [], [], {"okendo": CATEGORIES["okendo"]})
        self.assertEqual((self.count("reviews"), self.count("businesses"), self.count("products")), (1, 1, 1))

    def test_failed_load_saves_nothing(self):
        good, _, _ = pipeline.clean_all([okendo("a"), okendo("b", "Lid broke after one week")])
        good[1]["rating"] = 7
        with self.assertRaises(sqlite3.IntegrityError):
            pipeline.load(self.db, good, [], [], CATEGORIES)
        self.assertEqual((self.count("reviews"), self.count("businesses")), (0, 0))

    def test_reviewer_names_are_not_stored(self):
        self.load(okendo("a"), feefo("2026-02-01T00:00:00Z", "Good trip"))
        self.assertNotIn("Secret", "\n".join(self.db.iterdump()))

    def test_checks_notice_bad_data(self):
        self.load(okendo("a"))
        self.db.execute("UPDATE reviews SET body = 'mail me@site.com <br> now', reviewed_at = '01/02/2026'")
        self.assertEqual(sum(1 for bad in report.run_checks(self.db).values() if bad), 3)

    def export(self):
        paths = [Path(self.folder.name) / name for name in ("balanced.jsonl", "unbalanced.jsonl")]
        export(self.db, *paths)
        return [[json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] for path in paths]

    def test_training_export_is_balanced_and_unique(self):
        self.load(*[okendo(f"{stars}-{i}", f"Review number {i} with {stars} stars", stars)
                    for stars in (1, 3, 5) for i in range(stars * 5)], okendo("fr", "Très bon produit, je suis très content "
                    "de cet achat et de la livraison", 1))
        with mock.patch("data_cleaning.export.ON_HOLD", set()):
            balanced, unbalanced = self.export()
        for rows, sizes in ((balanced, [5, 5, 5]), (unbalanced, [5, 15, 25])):
            self.assertEqual([sum(r["label"] == name for r in rows) for name in ("negative", "neutral", "positive")], sizes)
            self.assertEqual(len({r["text"] for r in rows}), sum(sizes))

    def test_sources_on_hold_are_never_exported(self):
        self.load(okendo("a"), okendo("b", "Lid broke after one week", 1), feefo("2026-02-01T00:00:00Z", "Such a good trip"))
        _, unbalanced = self.export()
        self.assertEqual({r["source"] for r in unbalanced}, {"feefo"})


if __name__ == "__main__":
    unittest.main()
