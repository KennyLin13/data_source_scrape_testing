# Cleaning and loading

Turns the raw files from `data_ingestion/` into clean rows in the database.

## Running (from the repo root)
```bash
source myenv/bin/activate
pip install -r data_cleaning/requirements.txt
python -m data_cleaning load      # clean everything and load it (about a minute)
python -m data_cleaning report    # health checks and an overview
python -m data_cleaning export    # write the training file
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

## Training file
`data/training.jsonl` has one review per line with a label (1-2 stars negative, 3 neutral,
4-5 positive) and a fixed train / validation / test split. It contains English reviews of
3+ words, no repeated texts, equal numbers of each label, and takes turns between
businesses so large ones don't dominate.

## Known limits
- The label comes from the stars, and some people pick stars that don't match their words.
- The spam filter works on known phrases. New kinds of adverts can get through.
- Names that customers write inside a review ("Josh was great") are not removed.
- Times from REVIEWS.io have no time zone and are taken as UTC.
- Star shares don't show real satisfaction, because low ratings were collected on purpose.

| File | Job |
|---|---|
| `mappers.py` | One function per source: its fields to our fields |
| `text.py` | Cleans single values |
| `pipeline.py` | Runs the steps above and loads the database |
| `checks.sql` | Health checks: each query counts bad rows and should answer 0 |
| `report.py`, `export.py` | The report and the training file |
| `tests/` | Feeds in known bad data and checks the result |
