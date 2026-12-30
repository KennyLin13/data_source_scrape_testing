# Review Data Sources

Assessment of customer-review sources for a sentiment-analysis pilot.
Goal: a **live** source with **broad commercial relevance** (physical products
*and* services) that can be collected **repeatedly** through a **practical and
permitted** method. Every claim was tested by a probe on **2026-12-19** or **2026-12-23**.

## Recommendation
Updated on 2026-12-23. A source must be free, in English, made of real reviews, about well-known companies,
and have nothing in its terms or `robots.txt` that forbids using it. All tests and rejected sources: [commercial source candidates](docs/commercial_candidates.md).

| Role | Source | Why | New data | Details |
|---|---|---|---|---|
| **Main: services of large companies** | **REVIEWS.io** | About 263,000 reviews of 146 companies in retail, home, supermarkets, food, delivery, travel, telecom, energy and insurance. 1–5 stars, no key. Set up in the pipeline (41 companies collected so far). | **Continuous**: newest review same day | [reviews.io](docs/data_retrieved.md#reviewsio) |
| **Business software** | **WordPress.org plugin reviews** | 109,529 reviews of 30 plugins; 38,602 can be collected. From Google, PayPal, Facebook, Mailchimp, Stripe, Square, Cloudflare and others. 1–5 stars, read from the web pages. | **Continuous**: newest review same day | [wordpress](docs/data_retrieved.md#wordpressorg-plugin-reviews) |
| **Tours and cruises** | **Global Journeys** | 10,264 reviews of operators such as Trafalgar, APT, Intrepid, Viking and Princess. 1–5 stars but almost all positive, read from the web pages. | **Every few days**: newest review 9 days old when tested | [global journeys](docs/new_candidates.md#global-journeys) |
| **Consumer software** | **Firefox add-on reviews** | 34,064 written reviews of 37 products from LastPass, Bitwarden, Proton, Capital One, Rakuten, Norton, Grammarly, Zoom and others. 1–5 stars, no key. | **Continuous**: newest review same day | [firefox](docs/data_retrieved.md#firefox-add-on-reviews) |

**Still thin:** reviews of physical products, hotels and airlines.

**On hold:** Okendo (terms ban scraping without written consent) and Feefo (asks to be contacted before bulk storage).
**Development only:** Amazon Reviews 2023 and Google Local 2021 are large, but have no licence ([datasets](docs/datasets.md)).

**Corrected on 2026-12-21:** this page used to say that Okendo's terms allow collection. They don't: they ban scraping
"without the express prior written consent of Okendo". It also overstated Feefo's permission, gave its 12-month review count as
the total, and said the REVIEWS.io API needs keys.

**Removed: Google Play and Apple App Store.** Both work technically but conflict with their terms:
Apple bans automated analysis **and** AI training; Google's `robots.txt` blocks the endpoint the scraper uses and its Terms make that binding.
Legitimate route for later: clients can share reviews of **their own** apps via the App Store Connect API / Google Play Developer API.
([apple](docs/data_retrieved.md#apple-app-store) · [google play](docs/data_retrieved.md#google-play))

## Method
- **Test everything.** A claim counts as verified only if a probe showed it: data retrieved, an API response, or a quote printed from the live terms / docs page.
- **Small and polite.** A few requests per source, 1–2 s apart, honest User-Agent; `robots.txt` checked before every page fetch.
- **No review pages fetched where terms ban scraping**; no getting around blocks (no spoofing, proxies or CAPTCHA solving).

Evidence levels: ✅ data retrieved · 🟡 endpoint confirmed, needs key / payment · ❌ no permitted route · *(not verified)* = page unreadable, claim from secondary source.

```bash
# from the repo root
source myenv/bin/activate
cd source_testing && pip install -r requirements.txt
python -m probes.run_all              # every probe -> results/*.txt
python -m probes.run_all okendo feefo # selected probes
```

## Live sources (sorted by evidence)

| Source | Evidence | Covers | Result | Permission | Verdict |
|---|---|---|---|---|---|
| [**REVIEWS.io**](docs/data_retrieved.md#reviewsio) | ✅ | Large companies, mostly services | About 263,000 reviews of 146 companies | Docs: store reviews work without a key; terms ban collecting information about people, so names are dropped | **Recommended, main source** |
| [**WordPress.org plugins**](docs/data_retrieved.md#wordpressorg-plugin-reviews) | ✅ | Business software | 109,529 reviews of 30 plugins; 38,602 can be collected | No ban found; `robots.txt` allows it | **Recommended** |
| [**Firefox add-ons**](docs/data_retrieved.md#firefox-add-on-reviews) | ✅ | Software, online shopping, security | 34,064 written reviews of 37 products, mostly old | Creative Commons BY-SA | **Recommended** |
| [**Global Journeys**](docs/new_candidates.md#global-journeys) | ✅ | Tours and cruises | 10,264 reviews | No ban found; `robots.txt` allows it | **Recommended** |
| [Mangrove](docs/data_retrieved.md#mangrove) | ✅ | Restaurants, shops, hotels, books, music | 9,159 English reviews; about 220 of well-known shop and restaurant chains | Creative Commons, "even commercially" | Clear, but too few per company |
| [SaferProducts.gov](docs/data_retrieved.md#saferproductsgov) | ✅ | Household products | 67,894 consumer reports | US gov, public | Rejected: complaints only |
| [**Feefo**](docs/data_retrieved.md#feefo) | ✅ | Products + services | One retailer: 14k reviews in 12 months, 498k in total; 16/20 sampled merchants have reviews | Keyless, but docs ask to be contacted before storing reviews in bulk | On hold until Feefo agrees |
| [**Okendo**](docs/data_retrieved.md#okendo) | ✅ | Consumer products | 29k–325k reviews / brand; history to 2022 | **Terms ban scraping without written consent** | **On hold until Okendo consents** |
| [Inside Airbnb](docs/data_retrieved.md#inside-airbnb) | ✅ | Hospitality | 30k reviews for one city | CC BY 4.0 | Complement |
| [NHTSA](docs/data_retrieved.md#nhtsa-vehicle-complaints) | ✅ | Vehicles | 72–445 complaints / model, daily file | US gov, public; no written licence found | Complaints only |
| [Trusted Shops](docs/data_retrieved.md#trusted-shops) | ✅ | EU online shops | Median 713 reviews / shop, but API returns **only newest 10** | Keyless; terms silent | Backup |
| [openFDA](docs/data_retrieved.md#openfda-device-reports) | ✅ | Medical devices | 365k reports / 60 days, manufacturer-written | CC0 | Niche |
| [Bluesky](docs/data_retrieved.md#bluesky) | ✅ | Social mentions | ~24 posts / query, no ratings | Terms silent | Not reviews |
| [CFPB live](docs/data_retrieved.md#cfpb-complaints-live-api) | ✅ | Financial services | 20M records, **0 with text** | CC0 | Metadata only |
| [Steam](docs/data_retrieved.md#steam) | ✅ | Games | 1.5M reviews / game | API robots `Disallow: /` | Reference |
| [Google Play](docs/data_retrieved.md#google-play) | ✅ | Apps | 1,000 in 5 calls | **Breaks robots.txt + Google ToS** | **Removed** |
| [Apple App Store](docs/data_retrieved.md#apple-app-store) | ✅ | Apps | 500 / country | **Terms ban analysis + AI training** | **Removed** |
| [Best Buy](docs/endpoint_confirmed.md#best-buy) | 🟡 | Electronics | 403 key needed; docs show rating averages only | Official API | Get key to settle |
| [Google Places](docs/endpoint_confirmed.md#google-places) | 🟡 | Local businesses | Docs: max 5 reviews / place | Paid API | Too few |
| [Yelp](docs/endpoint_confirmed.md#yelp) | 🟡 | Local businesses | Docs: 3 excerpts × 160 chars | Terms ban scraping | Free route rejected; [licence possible](docs/commercial_candidates.md#yelp-insights) |
| [TripAdvisor](docs/endpoint_confirmed.md#tripadvisor) | 🟡 | Travel | 401 key needed | Terms ban scraping | Rejected |
| [Etsy](docs/endpoint_confirmed.md#etsy) | 🟡 | Handmade goods | 403 key needed | *(not verified)* | Not pursued |
| [Bazaarvoice](docs/endpoint_confirmed.md#bazaarvoice) | 🟡 | Retail widgets | Client passkey required | Client-only keys | Rejected |
| [Reddit](docs/endpoint_confirmed.md#reddit) | 🟡 | Discussion | 403 | Commercial use needs agreement | Rejected |
| [eBay](docs/endpoint_confirmed.md#ebay) | 🟡 | Marketplace | 403 | Terms ban scraping | Rejected |
| [Trustpilot](docs/endpoint_confirmed.md#trustpilot) | 🟡 | Cross-industry | 403 site + API | Terms ban scrapers | Scraping rejected; [licence possible](docs/commercial_candidates.md#trustpilot-data-solutions) |
| [CPSC SaferProducts](docs/endpoint_confirmed.md#cpsc-saferproducts) | 🟡 | Consumer products | 401 credentials | Gov API, registration | Use the [download](docs/data_retrieved.md#saferproductsgov) instead |
| [Goodreads](docs/no_route.md#goodreads) | ❌ | Books | — | Terms ban robots | Rejected |
| [IMDb](docs/no_route.md#imdb) | ❌ | Movies | Datasets: ratings only | Non-commercial | Rejected |
| [Amazon](docs/no_route.md#amazon) | ❌ | All products | No review API | Terms page 403 *(not verified)* | Rejected |
| [Walmart](docs/no_route.md#walmart) | ❌ | Retail | No public review API | Bot check *(not verified)* | Rejected |

## Existing datasets → [docs/datasets.md](docs/datasets.md)

| Dataset | Evidence | Covers | Size | Licence | Use |
|---|---|---|---|---|---|
| Amazon Reviews 2023 | ✅ read | Products | 275 GB | None ("research purposes") | Experiments |
| Google Local 2021 (Google Maps snapshot) | ✅ read | Local services | 89 MB for Alaska alone | None stated | Experiments |
| CFPB narratives archive | ✅ read | Financial services | 84 MB / 2 months | US gov | Finance text |
| Yelp Open Dataset | 🟡 page | Local businesses | — | "educational use" | Not commercial |

## Folder layout
```
README.md                 this summary
docs/data_retrieved.md    ✅ every source we pulled real data from
docs/new_candidates.md    second round of testing (2026-12-23)
docs/endpoint_confirmed.md  🟡 sources (API answered, key/payment needed)
docs/no_route.md          ❌ sources
docs/datasets.md          historical datasets
probes/                   one probe per source (run_all.py runs them all)
results/                  raw output of each probe (evidence)
sources/, core/           early prototype collectors; probe.py = first combined probe
```
