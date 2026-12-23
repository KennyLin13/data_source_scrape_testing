# Review Data Sources

Assessment of customer-review sources for a sentiment-analysis pilot.
Goal: a **live** source with **broad commercial relevance** (physical products
*and* services) that can be collected **repeatedly** through a **practical and
permitted** method. Every claim was tested by a probe on **2026-12-19**.

> **Update 2026-12-23:** Okendo is on hold and Feefo is paused until permission is clear. For
> larger mainstream companies, see [commercial source candidates](docs/commercial_candidates.md),
> which replaces the first two rows below as the way forward.

## Recommendation

| Role | Source | Why | New data | Details |
|---|---|---|---|---|
| **Primary: products + services** | **Feefo** | Verified-buyer reviews with separate product and service ratings, SKUs, keyless API, 3,760 merchants across retail, travel, insurance, finance, property. UK-centric. **Feefo asks to be contacted before its reviews are stored in bulk.** | **Continuous**: newest reviews 1–5 days old. Returns the last 12 months unless `since_period=all` is set | [feefo](docs/data_retrieved.md#feefo) |
| **On hold until Okendo consents: consumer products** | **Okendo** | **Terms ban scraping without Okendo's written consent.** Technically strong: keyless API behind thousands of Shopify brands; deep history (back to 2022), 100% review text, product IDs, verified-buyer flag. Skims alone: 325k reviews. US DTC brands, products only. | **Continuous**: newest review same day; ~150/day for one brand (Rhode); older reviews stay available | [okendo](docs/data_retrieved.md#okendo) |
| Services complement | Inside Airbnb | 124 cities, CC BY 4.0, real hospitality reviews. No star ratings. | **Quarterly** snapshots (latest Sep–Nov 2026); full review history in each | [inside_airbnb](docs/data_retrieved.md#inside-airbnb) |
| Product-complaint complement | NHTSA | Public US data, owner narratives per vehicle model. | **Daily**: bulk file updated 2026-12-19; newest complaint filed 2 days earlier | [nhtsa](docs/data_retrieved.md#nhtsa-vehicle-complaints) |
| Development only | Amazon Reviews 2023, Google Local 2021 | Large and rich, but research-only / no licence. | None (fixed snapshots) | [datasets](docs/datasets.md) |

*New-data column is based on the newest timestamps and recent review rates seen in a single run on 2026-12-19; a second run a few days later would confirm the rate directly.*

**Before scaling:** get written consent from Okendo and Feefo, covering storage and commercial / ML use.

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
| [**Feefo**](docs/data_retrieved.md#feefo) | ✅ | Products + services | One retailer: 14k reviews in 12 months, 498k in total; 16/20 sampled merchants have reviews | Keyless, but docs ask to be contacted before storing reviews in bulk | **Primary, once Feefo agrees** |
| [**Okendo**](docs/data_retrieved.md#okendo) | ✅ | Consumer products | 29k–325k reviews / brand; history to 2022 | **Terms ban scraping without written consent** | **On hold until Okendo consents** |
| [Inside Airbnb](docs/data_retrieved.md#inside-airbnb) | ✅ | Hospitality | 30k reviews for one city | CC BY 4.0 | Complement |
| [NHTSA](docs/data_retrieved.md#nhtsa-vehicle-complaints) | ✅ | Vehicles | 72–445 complaints / model, daily file | US gov, public | Complement |
| [Trusted Shops](docs/data_retrieved.md#trusted-shops) | ✅ | EU online shops | Median 713 reviews / shop, but API returns **only newest 10** | Keyless; terms silent | Backup |
| [Reviews.io](docs/data_retrieved.md#reviewsio) | ✅ | Large companies, mostly services | 41–75,093 / company, mostly unverified; some pages full of spam | Docs: store reviews work without a key; terms ban collecting information about people | Services, without names |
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
| [CPSC SaferProducts](docs/endpoint_confirmed.md#cpsc-saferproducts) | 🟡 | Consumer products | 401 credentials | Gov API, registration | Maybe later |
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
docs/endpoint_confirmed.md  🟡 sources (API answered, key/payment needed)
docs/no_route.md          ❌ sources
docs/datasets.md          historical datasets
probes/                   one probe per source (run_all.py runs them all)
results/                  raw output of each probe (evidence)
sources/, core/           early prototype collectors; probe.py = first combined probe
```
