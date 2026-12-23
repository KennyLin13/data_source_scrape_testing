# Review Data Ingestion

Phase I of a customer-sentiment pipeline: collect public reviews, clean and
structure them, and store them in a relational database.

| Step | Status | Where |
|---|---|---|
| 1. Identify data sources | Candidates for larger commercial sources [listed](source_testing/docs/commercial_candidates.md); access to be requested | [source_testing/](source_testing/README.md) |
| 2. Automated ingestion | Working; only REVIEWS.io is switched on | [data_ingestion/](data_ingestion/README.md) |
| 3. Database | Working, SQLite | [database/](database/README.md) |
| 4. Cleaning and loading | Working | [data_cleaning/](data_cleaning/README.md) |

## What can be used now
Status on 2026-12-23. Okendo was switched off and taken out of the training files.

| Part | Can be used? |
|---|---|
| Collector, cleaning steps, database | **Yes.** They don't depend on any one source: a new source needs one collector file and one mapping function |
| REVIEWS.io: 29,293 reviews | **With care.** Commercial use is not addressed, and some text [names people](data_cleaning/README.md#personal-information-in-reviewsio) |
| Feefo: 5,334 reviews | **Paused.** Existing reviews are still in the training files; nothing new is collected until Feefo explains its storage conditions |
| Okendo: 70,492 reviews | **No.** Needs written consent. Still stored locally, but not used |

**Training files without Okendo:** 33,351 usable reviews of 51 businesses. Only 805 are neutral, so
the balanced file has 2,415. [Balanced and real ratings compared](data_cleaning/README.md#balanced-sample-and-real-ratings).

## Sources

| Source | Businesses | Clean reviews | Covers | Permission |
|---|---|---|---|---|
| Okendo | 42 | 70,492 | Products: clothing, beauty, home, food, pets | **On hold: written consent needed** |
| REVIEWS.io | 41 | 29,293 | Services: delivery, telecom, energy, travel, retail | API docs allow store reviews without a key; terms ban collecting information about people, so names are dropped. Commercial use not addressed |
| Feefo | 10 | 5,334 | Services and products: travel, insurance, health, cars | **Paused: contact them first** |

Currys and Samsung on REVIEWS.io were tried and removed, because many of their positive
"reviews" were adverts. How the sources were chosen: [source_testing/](source_testing/README.md).

## How the data was collected
1. A config file lists the sources and businesses. Adding a business takes one line.
2. The collector reads each source's web API page by page, up to 100 reviews at a time.
3. It waits 1 to 5 seconds between requests, checks robots.txt, retries temporary errors and stops if access is refused.
4. It remembers which reviews it has, so later runs add only new ones.
5. Raw reviews are saved to files on the local computer, never to git.

Most reviews have 5 stars, so 1, 2 and 3 star reviews were **collected on purpose**. A
model needs enough unhappy and lukewarm examples to learn from.

## How it was cleaned
1. Every source's fields are given the same names.
2. HTML, invisible characters and garbled letters are fixed. Emails, links and long numbers are masked.
3. Ratings must be 1 to 5, dates become UTC, and the language is detected.
4. Bad reviews are left out and the reason is recorded:

| Left out because | Reviews |
|---|---|
| No text, only stars or emoji | 1,834 |
| Same text twice at one business | 1,118 |
| Spam, mostly "we recover your lost crypto" adverts | 217 |
| No rating | 34 |

## How it is stored
In SQLite: one database file on the local computer, designed to move to PostgreSQL later.

| Table | Holds |
|---|---|
| `sources` | The review platforms |
| `businesses` | Each company and its category |
| `products` | 16,308 products |
| `reviews` | Rating, title, text, date, language, verified or not |
| `collection_runs` | What each collection run did |

There is no table of reviewers, because names are personal data that training doesn't need.

## What was tested

| Test | Result |
|---|---|
| Is anything lost between the raw files and the database? | No. All 108,322 reviews are either stored or listed as left out, and ratings and dates match |
| Does collecting the same businesses again create duplicates? | No, 0 added (7 businesses, all three sources) |
| Does loading twice change anything? | No, the database is identical |
| Does the whole process work from an empty start? | Yes, on 2 Okendo brands: collected, cleaned and loaded, with all health checks passing |
| Health checks on the database | 11 of 11 pass |
| Cleaning tests with deliberately bad data | 16 of 16 pass |
| Are the switched-off sources really off? | Yes. Running them makes no requests, and neither training file has an Okendo review |
| Can a model learn from it without Okendo? | Partly. A simple trial model (word counts) got 75% right on 268 unseen balanced reviews. Trained on the unbalanced file it got 94%, but found only 4 of 91 neutral reviews |

The trial model was a one-off check and is not in this repo.

## Limits
- Star shares in the training files do not show how satisfied customers are.
- Without Okendo there are few neutral reviews (805) and few product reviews.
- Some people pick stars that don't match their words, and new kinds of spam can get past the filter.
- Okendo and Feefo raw files contain reviewer names. They stay on the local computer. Names written inside a review are not removed.
- Everything was collected in one evening, so reliability over weeks is not proven yet.

## Running it
After the one-time installs in the [step 2](data_ingestion/README.md) and [step 4](data_cleaning/README.md) READMEs:
```bash
source myenv/bin/activate
(cd data_ingestion && python -m ingestion run)   # collect new reviews
python -m data_cleaning load                     # clean them and load the database
python -m data_cleaning report                   # check the result
python -m data_cleaning export                   # write the training files
```
