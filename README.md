# Review Data Ingestion

Phase I of a customer-sentiment pipeline: collect public reviews, clean and
structure them, and store them in a relational database.

| Step | Status | Where |
|---|---|---|
| 1. Identify data sources | Four free sources [recommended](#recommended-sources); one is in the pipeline | [source_testing/](source_testing/README.md) |
| 2. Automated ingestion | Working; only REVIEWS.io is switched on | [data_ingestion/](data_ingestion/README.md) |
| 3. Database | Working, SQLite | [database/](database/README.md) |
| 4. Cleaning and loading | Working | [data_cleaning/](data_cleaning/README.md) |

## What can be used now
Status on 2026-12-23. Sources whose permission is unclear are switched off and left out of this page;
the step READMEs explain why.

| Part | Can be used? |
|---|---|
| Collector, cleaning steps, database | **Yes.** They don't depend on any one source: a new source needs one collector file and one mapping function |
| REVIEWS.io: 29,293 reviews | **Yes, without reviewer names.** Some review text still [names people](data_cleaning/README.md#personal-information-in-reviewsio) |

**For training:** REVIEWS.io gives 28,541 usable reviews: 22,122 negative, 358 neutral and 6,061 positive.
The training files still include some reviews from a paused source; see [step 4](data_cleaning/README.md#training-files).

## Recommended sources
Each one is free, needs no key or account, is in English, and has real 1–5 star reviews of well-known
companies. Nothing in their terms or `robots.txt` forbids using them. Tested on 2026-12-23; REVIEWS.io companies extended on 2026-12-29, WordPress.org and Firefox products on 2026-12-30.

| Source | What it covers | Size | New data | In the pipeline? |
|---|---|---|---|---|
| **[REVIEWS.io](https://www.reviews.io)** (main source) | **Retail:** Next, Primark, Pandora, ASOS, IKEA, eBay. **Home and DIY:** Wayfair, The Range, Home Depot, Screwfix. **Supermarkets:** Tesco, Asda, Aldi, M&S. **Beauty:** Boots, Notino, Ulta. **Food:** Uber Eats, Pizza Hut, Subway. **Delivery:** Royal Mail, DHL, Evri, DPD. **Travel:** easyJet, TUI, Trainline, Jet2holidays. **Telecom:** Vodafone, EE, BT. **Energy:** British Gas. **Insurance and roadside:** esure, RAC, The AA. **Banking:** Barclays | About 263,000 reviews of 146 companies | Same day | **Yes**. 41 companies collected; 105 more are set up but not collected yet |
| **[WordPress.org](https://wordpress.org/plugins/)** plugin reviews | **Business software:** Google, PayPal, Facebook, Mailchimp, Stripe, Square, WooCommerce, Cloudflare, Constant Contact, SiteGround, WPForms | 109,529 reviews of 30 plugins; 38,602 can be collected | Same day | Not yet |
| **[Firefox add-ons](https://addons.mozilla.org)** | **Consumer software:** LastPass, Bitwarden, NordVPN, Proton, Adblock Plus, Grammarly, DeepL, MetaMask, Rakuten, Capital One, Norton, Zoom | 34,064 written reviews of 37 products; about 23,000 are usable (English, 5+ words) | Same day | Not yet |
| **[Global Journeys](https://www.globaljourneys.com/reviews)** (travel agency) | **Tours and cruises:** Trafalgar, APT, Intrepid, G Adventures, Viking, Princess | 10,264 reviews | Every few days | Not yet |

**How they fit together:** REVIEWS.io shows how customers feel about a company's service, and is mostly
negative for many companies. WordPress.org and Firefox cover software from well-known brands: WordPress.org reviewers are
website owners and mostly positive (89% give 5 stars), and Firefox reviewers are everyday users.
Global Journeys adds long, detailed travel reviews, but almost all are positive (19 of 10,264 give 1 star).

**Good to know**
- REVIEWS.io's terms ban collecting information about people, so names are never saved.
- WordPress.org and Global Journeys are scraped from their web pages. WordPress.org shows at most 1,470 reviews per star level of a plugin and needs one page load per review, so all 38,602 would take about 13 hours.
- Firefox reviews are only about browser extensions and mostly old (about 64% are from before 2022 for the first 18 products).
- **Read one by one, 20 per star level:** 97 of 100 Firefox reviews and 96 of 100 WordPress.org reviews looked genuine. The products added on 2026-12-30 had a smaller check.
- Firefox reviews are Creative Commons: give credit, and share published adaptations under the same licence.
- **How the 105 new REVIEWS.io companies were chosen:** well-known brands with at least 150 reviews, a review in 2026, and at most 5 fakes in the newest 100. The fake count is a text search, so it is approximate.
- **Left out for too many fakes:** Amazon UK, Walmart, Best Buy, Etsy, Expedia, Santander, Capital One, Coinbase, Aviva and Tesco Bank, among others.
- The collector takes at most 1,000 reviews per company and run, so the 105 companies would add up to about 66,000.
- Reviews of physical products, hotels, airlines and banks are still thin.

How each was tested, what was rejected, and paid options: [commercial source candidates](source_testing/docs/commercial_candidates.md).

## Sources collected so far

| Source | Businesses | Clean reviews | Covers | Permission |
|---|---|---|---|---|
| REVIEWS.io | 41 | 29,293 | Services: delivery, telecom, energy, travel, retail | API docs allow store reviews without a key; terms ban collecting information about people, so names are dropped |

Currys and Samsung on REVIEWS.io were tried and removed, because many of their positive
"reviews" were adverts. How the sources were chosen: [source_testing/](source_testing/README.md).

## How the data was collected
1. A config file lists the sources and businesses. Adding a business takes one line.
2. The collector reads each source's web API page by page, up to 100 reviews at a time.
3. It waits at least 1 second between requests, checks robots.txt, retries temporary errors and stops if access is refused.
4. It remembers which reviews it has, so later runs add only new ones.
5. Raw reviews are saved to files on the local computer, never to git.

## How it was cleaned
1. Every source's fields are given the same names.
2. HTML, invisible characters and garbled letters are fixed. Emails, links and long numbers are masked.
3. Ratings must be 1 to 5, dates become UTC, and the language is detected.
4. Bad reviews are left out and the reason is recorded:

| Left out because | REVIEWS.io reviews |
|---|---|
| No text, only stars or emoji | 12 |
| Same text twice at one business | 324 |
| Spam, mostly "we recover your lost crypto" adverts | 213 |

## How it is stored
In SQLite: one database file on the local computer, designed to move to PostgreSQL later.

| Table | Holds |
|---|---|
| `sources` | The review platforms |
| `businesses` | Each company and its category |
| `products` | Products, for sources that review them |
| `reviews` | Rating, title, text, date, language, verified or not |
| `collection_runs` | What each collection run did |

There is no table of reviewers, because names are personal data that training doesn't need.

## What was tested

| Test (on everything collected so far) | Result |
|---|---|
| Is anything lost between the raw files and the database? | No. All 108,322 reviews are either stored or listed as left out, and ratings and dates match |
| Does collecting the same businesses again create duplicates? | No, 0 added (7 businesses) |
| Does loading twice change anything? | No, the database is identical |
| Does the whole process work from an empty start? | Yes, on 2 brands: collected, cleaned and loaded, with all health checks passing |
| Health checks on the database | 11 of 11 pass |
| Cleaning tests with deliberately bad data | 16 of 16 pass |
| Are the switched-off sources really off? | Yes. Running them makes no requests |
| Can a model learn from it? | Partly. A simple trial model (word counts) got 75% right on 268 unseen balanced reviews. Trained on the unbalanced file it got 94%, but found only 4 of 91 neutral reviews |

The trial model was a one-off check and is not in this repo.

## Limits
- Star shares in the training files do not show how satisfied customers are.
- REVIEWS.io has very few neutral reviews (358) and no product reviews.
- Some people pick stars that don't match their words.
- Some fake reviews get past the filter: vague praise such as "thankful for the team's consistent support", with no advert wording. A closer check of the 29,293 stored reviews found about 157 (0.5%), mostly "fund recovery" scams. The filter should be improved before the 105 new companies are loaded.
- Names written inside a review are not removed.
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
