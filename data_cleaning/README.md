# Cleaning and loading

Turns the raw files from `data_ingestion/` into clean rows in the database.

## Running (from the repo root)
```bash
source myenv/bin/activate
pip install -r data_cleaning/requirements.txt
python -m data_cleaning load      # clean everything and load it (about a minute)
python -m data_cleaning report    # health checks and an overview
python -m data_cleaning export    # write the training files
python -m unittest discover data_cleaning/tests -t .    # tests
```
Loading again is always safe: it gives the same result and never adds a review twice.

## What happens to a review
1. **One format.** Every source names its fields differently; `mappers.py` gives them the same names. One Feefo entry becomes several reviews.
2. **Text is cleaned.** HTML, invisible characters and garbled letters (`donâ€™t`) are fixed; emails, links and long numbers become `[email]`, `[url]` and `[number]`.
3. **Values are checked.** Ratings must be 1 to 5. Dates become UTC. The language is detected.
4. **Bad reviews are left out**, with the reason written to `data/rejected.csv`:

| Reason | Meaning |
|---|---|
| no text | Only stars, only emoji, or the site's own filler text |
| bad rating / bad date | Missing or impossible |
| spam | Adverts posted as reviews, mostly "we recover your lost crypto" |
| duplicate text | Same text of 5+ words at the same business; the oldest is kept |
| older version | The review was edited later; the newest is kept |

5. **It is saved** in one go: if anything fails, the database stays as it was.

## Training files
Both have one review per line with a label (1-2 stars negative, 3 neutral, 4-5 positive) and
a fixed train / validation / test split. Both hold English reviews of 3+ words with no repeated
texts, and nothing from a source on hold (`ON_HOLD` in `export.py`, now Okendo).

| File | Reviews | Contents |
|---|---|---|
| `data/training.jsonl` | 2,415 | **Balanced on purpose:** 805 of each label, taking turns between businesses |
| `data/training_unbalanced.jsonl` | 33,351 | Everything usable: 23,246 negative, 805 neutral, 9,300 positive |

## Balanced sample and real ratings
**Neither file shows how satisfied customers are.** The real shares come from the star totals
that the platforms report for the same businesses (read 2026-12-23), averaged so that every
business counts equally:

| Share of reviews | 1-2 stars | 3 stars | 4-5 stars |
|---|---|---|---|
| REVIEWS.io, real | 74% | 1.5% | 24% |
| REVIEWS.io, in our database | 77% | 1.4% | 22% |
| Feefo, real | 4% | 3% | 93% |
| Feefo, in our database | 15% | 6% | 79% |
| Okendo, in our database (on hold; real shares not measured) | 53% | 25% | 22% |
| `training.jsonl` | 33% | 33% | 33% |

- The two platforms differ because of who writes: Feefo's merchants invite every buyer, while on REVIEWS.io mostly unhappy customers of large companies post on their own.
- 3-star reviews are rare on both. The large neutral group used to come from Okendo, where low and middle ratings were collected on purpose (Okendo row: all reviews pooled).
- Use the balanced file to teach a model the three labels. Test it on the unbalanced file as well, and take any statement about real satisfaction from the platform totals.

## Personal information in REVIEWS.io
Its [terms](https://www.reviews.io/legal/termsconditions) ban anything that "harvests or otherwise
collects information about others without their express consent". What we actually collect:

| | |
|---|---|
| **Saved** | Review ID, type, stars, title, text, date, helpful count, verified flag |
| **Never saved** | Reviewer name, user ID, order ID, photos |
| **Masked in the database** | Emails, links, long numbers (the raw files on the local computer still have them) |
| **Still in the text** | Whatever customers typed themselves |

A pattern search of 28,984 English reviews estimates what is left in the text:
- **About 2%** name a person, usually staff ("I spoke to Yasmin").
- **Under 1% each** contain a title and surname, a signature, a postcode or a short order number.
- **Up to 1%** mention health or disability, which is sensitive.

The search misses some cases and flags some wrongly, so these are rough figures. We don't collect
reviewer profiles, but the text is not free of personal information. Whether the clause covers it
is for someone with legal responsibility to decide, ideally after asking REVIEWS.io.

## Known limits
- The label comes from the stars, and some people pick stars that don't match their words.
- The spam filter works on known phrases. New kinds of adverts can get through.
- Names that customers write inside a review ("Josh was great") are not removed; see [above](#personal-information-in-reviewsio).
- Times from REVIEWS.io have no time zone and are taken as UTC.

| File | Job |
|---|---|
| `mappers.py` | One function per source: its fields to our fields |
| `text.py` | Cleans single values |
| `pipeline.py` | Runs the steps above and loads the database |
| `checks.sql` | Health checks: each query counts bad rows and should answer 0 |
| `report.py`, `export.py` | The report and the training files |
| `tests/` | Feeds in known bad data and checks the result |
