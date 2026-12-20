# Review Data Sources

Assessment of customer-review sources for a sentiment-analysis pilot.
Goal: a **live** source with **broad commercial relevance** (physical products
*and* services) that can be collected **repeatedly** through a **practical and
permitted** method. Historical datasets are assessed separately (Part B).

All results come from probes run on **2026-12-19**. Raw output: `results/<source>.txt`.

## Key findings
1. **Feefo is the strongest live source for broad coverage.** It has a documented public API (no key), *verified-buyer* reviews with separate **product** and **service** ratings, product SKUs, and merchants across retail, travel, insurance, finance, property and automotive.
2. **Both app stores have a permission problem**, found by reading their terms:
   - **Apple:** *"You may not use any software, device, automated process … to scrape, copy, or perform measurement, analysis, or monitoring of … the Content"* and *"you may not use the Services, Content … to train, fine-tune, or improve any artificial intelligence model."*
   - **Google Play:** `robots.txt` disallows `/_` (the endpoint `google-play-scraper` calls) and `/store/getreviews`. Google's Terms ban *"using automated means to access content … in violation of … robots.txt."*
3. **Government complaint data is open and live, but it covers narrow sectors.** NHTSA covers vehicles and updates daily. openFDA covers medical devices. CFPB stopped publishing complaint text on 2026-08-14.
4. **Most big review sites have no permitted route.** Yelp, TripAdvisor, Trustpilot, eBay and Goodreads ban scraping (clauses quoted below). Their APIs either need keys and return only 3–5 reviews, or don't serve review text at all.

## Recommendation
| Role | Source | Why |
|---|---|---|
| **Primary live source** | **Feefo** | Products + services, verified buyers, SKUs, timestamps, documented keyless API, thousands of merchants. Main gaps: UK-centric, volume varies a lot per merchant. **Get Feefo's written OK for commercial/ML use before scaling.** |
| Services complement | Inside Airbnb | 124 cities, refreshed quarterly, CC BY 4.0, real hospitality reviews. No per-review star rating. |
| Physical-product complement | NHTSA complaints | Public US data, updated daily, detailed narratives per make/model/year. Complaints only (all negative), vehicles only. |
| Needs a decision from manager/legal | Google Play, Apple App Store | Best volume and coverage, but the terms quoted above conflict with model training. |
| Development / experiments | Amazon Reviews 2023, Google Local 2021 | Large, rich, but research-only or no stated licence (Part B). |

---

## Method
- **Test everything, trust nothing.** Every source has a probe in `probes/`. A claim counts as verified only if a probe showed it: data retrieved, an API response, or a quote printed from the live terms/docs page (`quote_terms` in `probes/common.py`).
- **Small and polite.** A handful of requests per source, 1–2 s apart, honest User-Agent.
- **`robots.txt` is checked before every web page fetch.** Pages it disallows are not fetched.
- **No review pages fetched from sites whose terms ban scraping.** For those, the probe only checks `robots.txt`, quotes the terms, and calls the official API without a key.
- **No getting around blocks.** No browser spoofing, proxies or CAPTCHA solving.

**Evidence levels used below**
- ✅ **Data retrieved:** we pulled real review/complaint records ourselves
- 🟡 **Endpoint confirmed:** API exists and answered, but needs a key / payment / approval; no data retrieved
- ❌ **No route:** no API serves review text, and the terms or `robots.txt` bar scraping
- *(not verified)*: we tried to read the page but were blocked, so the claim rests on secondary sources

```bash
source myenv/bin/activate
pip install -r requirements.txt
python -m probes.run_all                  # every probe -> results/*.txt
python -m probes.run_all feefo nhtsa      # selected probes
BESTBUY_API_KEY=... python -m probes.run_all bestbuy
```

---

# Part A: Live sources

## Comparison (sorted by evidence level)

| Source | Evidence | Covers | What we got | Ratings / time / IDs | Repeatable | Permission (from our probes) | Verdict |
|---|---|---|---|---|---|---|---|
| **Feefo** | ✅ | Products **+** services | 14,092 reviews for one retailer; 16/20 sampled merchants have reviews | ✅ / ✅ / SKU | ✅ API | Keyless GET documented by Feefo; robots allows API | **Primary** |
| Inside Airbnb | ✅ | Services (hospitality) | 30,251 reviews for Albany alone, 2014→2026 | ❌ stars / ✅ / listing ID | ✅ quarterly | CC BY 4.0 (quoted) | **Complement** |
| NHTSA complaints | ✅ | Physical products (vehicles) | 72–445 complaints per model; filed up to 12/17/2026 | ❌ / ✅ / make-model-year | ✅ daily file | US gov, `accessLevel public` | **Complement** |
| Google Play | ✅ | Apps for every industry | 1,000 reviews in 5 calls | ✅ / ✅ / ✅ | ✅ | **robots.txt disallows endpoint; Google ToS binds robots.txt** | Needs sign-off |
| Apple App Store | ✅ | Apps for every industry | 500 per app per country | ✅ / ✅ / ✅ | ✅ (weekly) | **Terms ban scraping and AI training** | Needs sign-off |
| Reviews.io | ✅ | Retail brands | 211–1,803 reviews per brand | ✅ / ✅ / ✅ | ✅ | Keyless widget endpoint; terms silent; official API needs keys | Grey, low volume |
| Steam | ✅ | Games only | 1.5 M reviews for one game | ✅ / ✅ / ✅ | ✅ | API host robots `Disallow: /`; terms frame use as app display | Reference only |
| openFDA devices | ✅ | Medical devices | 364,887 reports in 60 days | ❌ / ✅ / brand | ✅ | CC0, commercial use OK (quoted) | Niche |
| Bluesky | ✅ | Anything (social posts) | 21–24 posts per query | ❌ / ✅ / post ID | ✅ | Terms: no scraping clause found | Mentions, not reviews |
| CFPB complaints (live) | ✅ | Financial services | 20 M records, **0 with text** | ❌ / ✅ / company | ✅ | CC0 | Metadata only |
| Best Buy | 🟡 | Electronics | 403 "API Key" | Docs show rating *aggregates* only | — | Official API; key needed | Get key to settle |
| Google Places | 🟡 | Local businesses | 403 key needed | Docs: **max 5 reviews** per place | — | Paid API | Too few reviews |
| Yelp | 🟡 | Local businesses | 400 auth needed | Docs: **3 excerpts × ~160 chars** | — | Terms ban scraping (quoted) | Rejected |
| TripAdvisor | 🟡 | Travel | 401 key needed | 5-review limit *(not verified)* | — | Terms ban scraping (quoted) | Rejected |
| Etsy | 🟡 | Handmade goods | 403 key needed | — | — | API terms *(not verified: 403)* | Untested beyond key |
| Bazaarvoice | 🟡 | Retail widgets (many stores) | "passKey invalid" | — | — | Keys issued to client retailers only | Rejected |
| Reddit | 🟡 | Anything (discussion) | 403 | No ratings | — | Commercial use needs agreement (quoted) | Rejected |
| eBay | 🟡 | Marketplace | 403 | — | — | Terms ban scraping (quoted); robots disallows reviews | Rejected |
| Trustpilot | 🟡 | Cross-industry | 403 (site and API) | — | — | Terms ban scrapers (quoted); robots disallows reviews | Rejected |
| CPSC SaferProducts | 🟡 | Consumer products | 401 incidents API | — | — | Gov API, credentials required | Needs registration |
| Goodreads | ❌ | Books | — | — | — | Terms ban robots (quoted) | Rejected |
| IMDb | ❌ | Movies | — | Datasets: ratings only | — | Datasets non-commercial (quoted) | Rejected |
| Amazon | ❌ | Broadest products | — | — | — | No review API; terms page 403 *(not verified)* | Rejected |
| Walmart | ❌ | Broad retail | — | — | — | Terms page shows bot check *(not verified)* | Rejected |

## ✅ Data retrieved

### Feefo: `probes/feefo.py` ➕ *new*
- UK review platform; merchants invite **verified buyers** to review **products and service separately**
- **Docs verified**: Feefo's help centre shows plain GET calls with only `merchant_identifier` (quoted in results)
- **Verified**: no key needed; `robots.txt` allows `api.feefo.com`
- **Verified volume**: Cotswold Outdoor: 14,092 reviews (8,969 service ratings, 17,739 product ratings); product endpoint pages 1 and 50 both full
- **Verified services**: Simply Business (insurance): 320 service reviews
- **Verified text rate**: 18/25 and 24/28 product ratings on two pages had review text
- **Verified fields**: product title, **SKU**, rating 1–5, text, ISO timestamp, `feefoVerified` flag
- **Verified coverage**: public sitemap lists **3,760 merchants**. Of 20 random ones, all answered but **4 had 0 reviews**; the rest ranged 3 → 7,012 (median ≈ 30), spanning estate agents, travel, finance, retail, wellness, vehicle leasing
- Many big names (Argos, Screwfix, TUI, Direct Line) return *"'Closed' account"* → only current Feefo customers are available
- Weak spots: UK-centric; per-merchant volume uneven; sitemap last modified 2023 (merchant list may be stale)
- Terms: merchant T&Cs had no scraping clause; no consumer terms page found → **ask Feefo for written confirmation**
- **Use for: primary broad product + service source**

### Inside Airbnb: `probes/inside_airbnb.py` ➕ *new*
- **Verified licence**: "available … under the Creative Commons Attribution 4.0 International (CC BY 4.0) licence" (quoted)
- **Verified cadence**: "quarterly datasets … covering approximately the last 12 months"; snapshots dated 2026-09-14 → 2026-11-09
- **Verified**: 124 cities have `reviews.csv.gz`; Albany alone: 30,251 reviews, 2014-07-01 → 2026-09-14
- Fields: listing_id, review id, date, reviewer id/name, comments. **No per-review star rating**
- Caveat: Inside Airbnb collects this from Airbnb; Airbnb's own terms are a separate question
- **Use for: services/hospitality text at scale**

### NHTSA vehicle complaints: `probes/nhtsa.py` ➕ *new*
- US Dept. of Transportation; owners describe defects in their own words
- **Verified**: no key; 2022 Camry 72, 2023 Model 3 445, 2021 Escape 395 complaints; newest filed 12/17/2026
- **Verified daily refresh**: bulk file `FLAT_CMPL.zip` (380 MB) `Last-Modified: Sat, 19 Dec 2026`
- Model names must match NHTSA spelling exactly ("model y", "f-150" returned 0) → look up with `/products/vehicle/models`
- Fields: summary (free text), components, crash/fire/injuries, incident and filing dates, partial VIN
- Complaints only (negative by nature), vehicles only
- **Use for: physical-product complaint text**

### Google Play (`google-play-scraper`): `probes/google_play.py`
- **Verified**: 5 pages × 200 = 1,000 reviews; token still returned (deeper is possible)
- **Verified coverage**: bank (Chase), airline (Delta), retailer (Walmart) apps all return reviews
- Fields: score (int), text, `datetime`, thumbsUp, versions, dev reply, UUID
- **Verified permission problem**: `robots.txt` → `Disallow: /_` (covers `/_/PlayStoreUi/data/batchexecute`, which the library calls) and `Disallow: /store/getreviews`
- **Verified**: Google Terms prohibit *"using automated means to access content … in violation of the machine-readable instructions on our web pages (for example, robots.txt …)"*
- Official Google Play Developer API only serves your **own** apps
- **Not usable without a deliberate decision from manager/legal**

### Apple App Store (RSS): `probes/apple_appstore.py`
- **Verified cap**: pages 1–10 × 50; page 11 → HTTP 400. For WhatsApp that window covers only **~7 days**
- **Verified**: us / gb / de / jp return different reviews (0 overlap) → per-country volume
- **Intermittent**: on one run `page=1` returned 0 reviews while pages 2–10 returned 50; on the next run page 1 was fine. `sources/appstore.py` stops at the first empty page, so it can silently collect nothing
- Fields: rating, title, body, timestamp, app version, votes, stable ID
- **Verified permission problem** (Apple Media Services Terms, quoted): no automated scraping, copying, analysis or monitoring of content, and **no use of content to train AI models**
- `robots.txt` allows the feed URL, but the terms are explicit
- **Not usable for model training under these terms**

### Reviews.io: `probes/reviews_io.py` ➕ *new*
- **Verified**: `api.reviews.io/merchant/reviews?store=…` answers without a key; `robots.txt` allows it; pagination works (no overlap page 0 vs 5)
- **Verified volume**: lookfantastic 1,439 · boohoo 1,803 · superdry 253 · gymshark 211 · body shop 219
- Low averages (lookfantastic 1.3, gymshark 1.7, boohoo 2.1) and `verified_buyer: "no"` suggest these are unclaimed company pages, not merchant-collected reviews
- **Verified**: terms page has no scraping/robot clause. Official developer API is documented as needing store + API keys → keyless endpoint is the public widget feed (**grey**)
- **Smaller than Feefo, weaker verification; backup only**

### Steam: `probes/steam.py`
- **Verified**: `IUserReviewsService/GetAppReviews` works without a key; cursor pagination; CS2 has 1.5 M reviews
- **Verified**: old `store.steampowered.com/appreviews/` now redirects to the store homepage (retired)
- **Verified**: `api.steampowered.com/robots.txt` is `Disallow: /`; API terms describe use for "presenting the Steam Data to end users via a web site, software application" registered with a key
- Dota 2 (570) returned only 2 reviews → test several apps
- **Games only → benchmark/reference**

### openFDA device reports: `probes/openfda.py` ➕ *new*
- **Verified licence**: CC0, "even for commercial purposes, all without asking permission" (quoted)
- **Verified**: 364,887 reports in the last 60 days; no key needed (lower rate limit)
- Narratives are mostly written by **manufacturers**, not consumers (see sample)
- **Niche (medical devices); not a customer-voice source**

### Bluesky: `probes/bluesky.py` ➕ *new*
- **Verified**: public search API works without login; 21–24 recent posts per query with cursor
- **Verified**: terms page has no scraping clause (only moderation wording matched)
- Noisy: "Delta Air Lines" returns flight-tracker bots; no ratings or product IDs
- **Brand mentions, not reviews: maybe later for complaint discovery**

### CFPB complaints (live API): `probes/cfpb.py`
- **Verified**: 20 M records, CC0, updated daily, no key
- **Verified**: **0 of 50** records had narrative text, including ones from before Aug 2026
- CFPB stopped publishing narratives on 2026-08-14 → text only in the archive (Part B)
- **Live = metadata only**

## 🟡 Endpoint confirmed, no data retrieved

### Best Buy: `probes/bestbuy.py`
- **Verified**: `/v1/reviews` answers 403 *"We were unable to locate your API Key."*
- **Verified**: official docs page does **not** mention a Reviews API or `/v1/reviews`. It only shows `customerReviewAverage` / `customerReviewCount` on products
- Together with the `bestbuy` npm wrapper dropping reviews, review **text** is probably gone
- **Next step (cheap)**: free key from developer.bestbuy.com, then `BESTBUY_API_KEY=… python -m probes.run_all bestbuy`

### Google Places
- **Verified docs**: "A maximum of 5 reviews can be returned" per place; API 403 without key
- **Rejected: 5 reviews per business is too few**

### Yelp
- **Verified terms**: "Use any robot, spider … to access, retrieve, copy, scrape …" is prohibited
- **Verified docs**: "Three review excerpts … of approximately 160 characters each"; API 400 without auth
- **Rejected**

### TripAdvisor
- **Verified terms**: bans "any robot, spider, scraper or other automated means"
- API 401 without key. The 5-reviews-per-location limit could not be checked (docs site robots-blocked) *(not verified)*
- **Rejected**

### Etsy
- API 403: key required (`keystring:shared_secret`)
- API terms page returned 403 *(not verified)*
- **Not pursued:** narrow category; would need key + terms review

### Bazaarvoice (powers reviews on Target, Home Depot, Sephora and others)
- **Verified**: API answers "The passKey provided is invalid" without a client key
- Keys are issued to retailers for their own sites; reusing a key embedded in a store page is not a permitted route
- **Rejected**

### Reddit
- **Verified terms**: Data API use "for commercial purposes … or for any use that is not expressly permitted" needs a separate agreement
- `robots.txt` disallows generic agents; unauthenticated API → 403; no ratings
- **Rejected**

### eBay
- **Verified terms**: users may not "use any robot, spider, scraper, data mining tools …"
- `robots.txt` disallows product-review pages; Browse API → 403 without OAuth
- **Rejected**

### Trustpilot: `sources/trustpilot.py`
- **Verified terms**: covers access "through use of automated technologies such as AI agents or screen scrapers"
- `robots.txt` disallows review pages; earlier test hit an AWS WAF challenge; API → 403
- Official Business/Partner API is the only legitimate route
- **Rejected**

### CPSC SaferProducts
- Incidents API → 401 (credentials required). Public recalls API works but recalls are not consumer reviews
- **Possible later:** consumer product incident narratives if registration is granted

## ❌ No permitted route

### Goodreads
- **Verified terms**: bans "any use of data mining, robots, or similar data gathering and extraction tools"
- API page is robots-disallowed (API closed to new keys since 2020: *not verified*)
- **Rejected**

### IMDb
- `robots.txt` disallows review pages *and* the conditions page
- **Verified**: official datasets are "for personal and non-commercial use" and contain `title.ratings.tsv` (averages), **no review text**
- **Rejected**

### Amazon
- No public review API. `robots.txt` allows `/product-reviews/`, but the Conditions of Use page returned 403, so the anti-scraping clause is *not verified* by us
- Login-wall reports (late 2024) come from vendor blogs *(not verified)*
- **Rejected as live source; see Amazon Reviews 2023 in Part B**

### Walmart
- `robots.txt` allows `/reviews/product/`, but the terms page served a "Robot or human?" check *(not verified)*
- Official Reviews API docs are for Marketplace sellers *(page is JS-rendered; not verified)*
- **Rejected**

---

# Part B: Existing datasets (development & experiments)
Probe: `probes/datasets.py`. Each file is checked by reading a slice of it (HTTP Range).

| Dataset | Evidence | Covers | Size | Fields verified | Licence (as found) | Use |
|---|---|---|---|---|---|---|
| Amazon Reviews 2023 | ✅ read | Products (34 categories) | 275.4 GB | rating, title, text, asin, timestamp, helpful_vote, verified_purchase | **None**: maintainers "not in a position to assign a license … primarily for research purposes" (quoted) | Experiments |
| Google Local Reviews 2021 | ✅ read | Local businesses / services (per US state) | Alaska file alone 89 MB | rating, text, time, owner response, gmap_id | No licence text on page (citation only) | Experiments |
| CFPB narratives archive | ✅ read | Financial services | 84 MB per 2-month export | narrative, product, issue, company, dates | US government publication | Finance complaint text |
| Yelp Open Dataset | 🟡 page only | Local businesses | — | not downloaded (licence form) | "intended for educational use" (quoted); HF mirror `license:other` | Education only |

### Amazon Reviews 2023
- **Verified**: not gated; 34 category files, 275.4 GB; first record of `Appliances.jsonl` read
- Richest product dataset found, but no licence → research only; check before commercial use

### Google Local Reviews 2021
- **Verified**: `review-Alaska.json.gz` (89 MB) read; fields include rating, text, business response, Google Maps ID
- Good services coverage (restaurants, shops, clinics, hotels …); research use

### CFPB narratives archive (2011 → 2026-08-14)
- **Verified page text**: "Archive of consumer complaints received December 1, 2011 through August 14, 2026"
- **Verified**: Jul–Aug 2025 export; first 4,033 rows read, **979 had narrative text**
- Complaint text for banks, lenders, credit bureaus, debt collectors; no star ratings

### Yelp Open Dataset
- **Verified page text**: "intended for educational use"; download requires accepting a licence form (not done)
- **Not for commercial pilot**

---

## Repo layout
```
probes/              one probe per source, run via run_all.py
  common.py          polite GET, robots.txt check, terms/docs quoting
  restricted_sites.py  sources with no keyless route (terms quotes + unauth API check)
  datasets.py        historical datasets (range-read checks)
results/             raw output of each probe run (evidence)
sources/, core/      early prototype collectors (Apple, Google Play, Trustpilot)
probe.py             first combined probe (v3) and probe_output.txt
```

## Secondary sources consulted (claims above that we could not verify ourselves)
- Amazon login wall: https://www.freecodecamp.org/news/how-to-scrape-amazon-product-reviews-behind-a-login/
- TripAdvisor 5-review limit: https://tripadvisor-content-api.readme.io/reference/getlocationreviews
- Goodreads API closure: https://www.goodreads.com/topic/show/21788520-api-deprecation
- Best Buy wrapper dropping reviews: https://socket.dev/npm/package/bestbuy/diff/2.0.0
- CFPB narrative decision: https://www.consumerfinancemonitor.com/2026/08/18/cfpb-ends-publication-of-consumer-complaint-narratives-and-data-visualizations/
- Walmart seller Reviews API: https://developer.walmart.com/us-marketplace/docs/reviews-api-overview
