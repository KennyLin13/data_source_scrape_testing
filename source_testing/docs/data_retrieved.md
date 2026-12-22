# ✅ Data retrieved
Sources we pulled real reviews / complaints from ourselves, in the same order as the README table.
Raw output for each is in [`results/`](../results/).

**Contents:** [Feefo](#feefo) · [Okendo](#okendo) · [Inside Airbnb](#inside-airbnb) · [NHTSA vehicle complaints](#nhtsa-vehicle-complaints) · [Trusted Shops](#trusted-shops) · [Reviews.io](#reviewsio) · [openFDA device reports](#openfda-device-reports) · [Bluesky](#bluesky) · [CFPB complaints (live API)](#cfpb-complaints-live-api) · [Steam](#steam) · [Google Play](#google-play) · [Apple App Store](#apple-app-store)

---

## Feefo
➕ *new*
Probe: [`probes/feefo.py`](../probes/feefo.py) · Raw output: [`results/feefo.txt`](../results/feefo.txt)

**What it is:** UK review platform. Merchants invite **verified buyers** to rate the **product and the service separately**.

### Verified
- **Docs**: Feefo's help centre shows plain GET calls with only `merchant_identifier` (quoted in results). It also says the API is "not suitable as a means of batch retrieving review content if you plan to self-host the data" and to "contact us" for that ([source](https://help.feefo.com/knowledge-base/reviews-api-detail), read 2026-12-21)
- **No key needed**; `robots.txt` allows `api.feefo.com`
- **Volume**: Cotswold Outdoor: 14,092 reviews in the **last 12 months**, the API's default (8,969 service ratings, 17,739 product ratings); 497,752 in total with `since_period=all` (2026-12-21). Product pages 1 and 50 both full
- **Services**: Simply Business (insurance): 320 service reviews
- **Text rate**: 18/25 and 24/28 product ratings on two pages had text
- **Fields**: product title, **SKU**, rating 1–5, text, ISO timestamp, `feefoVerified`
- **Coverage**: public sitemap lists **3,760 merchants**. Of 20 random ones all answered, **4 had 0 reviews**, the rest 3 → 7,012 (median ≈ 30): estate agents, travel, finance, retail, wellness, vehicle leasing

### Caveats
- Many big names (Argos, Screwfix, TUI, Direct Line) return *"'Closed' account"* → only current Feefo customers
- UK-centric; volume uneven per merchant; sitemap last modified 2023
- Merchant T&Cs have no scraping clause; no consumer terms page found → **ask Feefo for written OK to store reviews and for commercial / ML use**

**Use for: primary broad product + service source, once Feefo agrees.**

---

## Okendo
➕ *new: replaces the app stores*
Probe: [`probes/okendo.py`](../probes/okendo.py) · Raw output: [`results/okendo.txt`](../results/okendo.txt)

**What it is:** review platform behind thousands of Shopify consumer brands (apparel, beauty, home, jewelry, food …). Each brand's reviews are served by Okendo's **Storefront REST API**, the interface its on-site widgets use.

### Verified
- **No key needed**: `api.okendo.io/v1/stores/{store_id}/reviews` and `/review_aggregate` answer without authentication
- **Volume** (`review_aggregate`):

  | Brand | Category | Reviews |
  |---|---|---|
  | Skims | Apparel | 325,328 |
  | Rhode | Skincare | 105,901 |
  | Purdy & Figg | Home cleaning | 75,235 |
  | Tula | Skincare | 50,804 |
  | Manly Bands | Jewelry | 29,117 |
  | Osea | Skincare | 28,969 |

- **Deep pagination**: cursor `nextUrl`, 100 per page; 5 pages = 500 unique reviews; `orderBy=date asc` reaches the **oldest reviews (2022-06-29)** → real history, not a rolling window
- **Text**: 500 / 500 reviews had a body
- **Fields**: rating 1–5, title, body, ISO timestamp, product ID + name, `isRecommended`, `isIncentivized`, helpful / unhelpful votes, language, reviewer country, `isVerified` buyer flag, optional reviewer attributes (e.g. age range, skin type)
- **Terms** (Okendo end-user terms, quoted): no access "by any means (automated or otherwise) **other than through our currently available, published interfaces** that are provided by Okendo (and only pursuant to those terms and conditions)". The next clause bans: "**scrape the Services, and particularly scrape Content (as defined below) from the Services, without the express prior written consent of Okendo**" ([source](https://okendo.io/legal-end-users/), dated 2025-04-03) → **written consent needed**. Using the keyless API may count as a published interface, but only Okendo can confirm that. *An earlier version of this page wrongly said there was no scraping clause*
- **Discovery**: a brand's store ID is on its public homepage; `find_store_id()` reads one page (robots permitting) and checks candidates against the API. 6 of 15 brands tried use Okendo

### Not verified / caveats
- Okendo's docs site returned an empty page during testing, so "public, no authentication" comes from secondary sources (search results). The API behaviour itself is verified
- `api.okendo.io/robots.txt` returned 403 (no rules readable)
- **Products only** (no services); mostly **US DTC brands**, no big-box retailers
- No public brand directory → building a store list takes one homepage request per brand
- Reviewer names and attributes (age range, skin concerns) are **personal data**: drop or pseudonymise before storage
- Individual brands' website terms may add their own restrictions: check before scaling

**Use for: physical consumer products with deep history and full text (the role the app stores were filling).**

---

## Inside Airbnb
➕ *new*
Probe: [`probes/inside_airbnb.py`](../probes/inside_airbnb.py) · Raw output: [`results/inside_airbnb.txt`](../results/inside_airbnb.txt)

### Verified
- **Licence** (quoted): "available … under the Creative Commons Attribution 4.0 International (CC BY 4.0) licence"
- **Cadence** (quoted): "quarterly datasets … covering approximately the last 12 months"; snapshots 2026-09-14 → 2026-11-09
- **124 cities** have `reviews.csv.gz`; Albany alone: **30,251 reviews**, 2014-07-01 → 2026-09-14
- Fields: listing_id, review id, date, reviewer id / name, comments

### Caveats
- **No per-review star rating**
- Inside Airbnb collects the data from Airbnb; Airbnb's own terms are a separate question

**Use for: services / hospitality text at scale.**

---

## NHTSA vehicle complaints
➕ *new*
Probe: [`probes/nhtsa.py`](../probes/nhtsa.py) · Raw output: [`results/nhtsa.txt`](../results/nhtsa.txt)

### Verified
- US Dept. of Transportation; no key; data.gov lists `accessLevel public`
- 2022 Camry 72 · 2023 Model 3 445 · 2021 Escape 395 complaints; newest filed 12/17/2026
- **Daily refresh**: bulk `FLAT_CMPL.zip` (380 MB) `Last-Modified: Sat, 19 Dec 2026`
- Fields: free-text summary, components, crash / fire / injuries, incident and filing dates, partial VIN

### Caveats
- Model names must match NHTSA spelling ("model y", "f-150" → 0); look up via `/products/vehicle/models`
- Complaints only (negative by nature); vehicles only

**Use for: physical-product complaint text.**

---

## Trusted Shops
➕ *new*
Probe: [`probes/trusted_shops.py`](../probes/trusted_shops.py) · Raw output: [`results/trusted_shops.txt`](../results/trusted_shops.txt)

**What it is:** European review platform for online shops; each review rates **DELIVERY, GOODS and SERVICE** separately.

### Verified
- Public REST API (`api.trustedshops.com/rest/public/v2/shops/{tsId}/…`) answers **without a key**; `robots.txt` allows it
- **Coverage**: 14,384 member shops in the German sitemap alone (sitemaps exist for 17 countries)
- **Volume**: 24 / 25 random shops have reviews; median 713, max 75,316 (reuter.de)
- Platform terms (German) contain no scraping / crawler clause

### The catch (verified)
- The API **ignores `page`, `size`, `startDate` and `endDate`**: every request returns the same **10 newest reviews**
- Text: 4 / 10 and 7 / 10 reviews had a comment; the rest are ratings only
- So collection = poll each shop regularly and keep new reviews. Busy shops (reuter.de ≈ 33 reviews / day) would still be under-sampled

**Use for: backup / European shop-service signal; too shallow to be primary.**

---

## Reviews.io
➕ *new*
Probe: [`probes/reviews_io.py`](../probes/reviews_io.py) · Raw output: [`results/reviews_io.txt`](../results/reviews_io.txt)

### Verified
- `api.reviews.io/merchant/reviews?store=…` answers without a key; `robots.txt` allows it; pagination works (no overlap page 0 vs 5)
- Volume: lookfantastic 1,439 · boohoo 1,803 · superdry 253 · gymshark 211 · the body shop 219
- Terms page has no scraping / robot clause, but bans anything that "harvests or otherwise collects information about others without their express consent" → drop names and user IDs
- **Docs** for `api.reviews.io/reviews`: `type=store_review` "will work without an apikey" ([source](https://developer.reviews.io/reference/899f58c2c4431ec1000ec59a38b2916b.md), read 2026-12-21)

### Caveats
- Low averages (lookfantastic 1.3, gymshark 1.7, boohoo 2.1) and `verified_buyer: "no"` → unclaimed company pages, not merchant-collected reviews
- Some pages are full of adverts posted as reviews (Currys, Samsung)
- Silent on commercial and AI use → ask before relying on it

**Use for: service reviews of large companies, without reviewer names.**

---

## openFDA device reports
➕ *new*
Probe: [`probes/openfda.py`](../probes/openfda.py) · Raw output: [`results/openfda.txt`](../results/openfda.txt)

### Verified
- **Licence** (quoted): CC0, "even for commercial purposes, all without asking permission"
- 364,887 reports in the last 60 days; no key needed (lower rate limit)

### Caveats
- Narratives are mostly written by **manufacturers**, not consumers
- Medical devices only

**Niche; not a customer-voice source.**

---

## Bluesky
➕ *new*
Probe: [`probes/bluesky.py`](../probes/bluesky.py) · Raw output: [`results/bluesky.txt`](../results/bluesky.txt)

### Verified
- Public search API works without login; 21–24 recent posts per query, with cursor
- Terms page has no scraping clause

### Caveats
- Noisy ("Delta Air Lines" returns flight-tracker bots); no ratings or product IDs

**Brand mentions, not reviews: maybe later for complaint discovery.**

---

## CFPB complaints (live API)
Probe: [`probes/cfpb.py`](../probes/cfpb.py) · Raw output: [`results/cfpb.txt`](../results/cfpb.txt)

### Verified
- 20 M records, CC0, updated daily, no key
- **0 of 50** records had narrative text, including ones from before Aug 2026

### Why
- CFPB stopped publishing narratives on 2026-08-14; text survives only in the archive ([datasets](datasets.md))

**Live = structured metadata only.**

---

## Steam
Probe: [`probes/steam.py`](../probes/steam.py) · Raw output: [`results/steam.txt`](../results/steam.txt)

### Verified
- `IUserReviewsService/GetAppReviews` works without a key; cursor pagination; CS2 has 1.5 M reviews
- Old `store.steampowered.com/appreviews/` URL now redirects to the store homepage (retired)
- `api.steampowered.com/robots.txt` is `Disallow: /`; API terms describe use for "presenting the Steam Data to end users via a web site, software application" registered with a key

### Caveats
- Dota 2 (570) returned only 2 reviews → test several apps
- **Games only**

**Benchmark / reference only.**

---

## Google Play
*not recommended (legal)*
Probe: [`probes/google_play.py`](../probes/google_play.py) · Raw output: [`results/google_play.txt`](../results/google_play.txt)

### What works technically (verified)
- `google-play-scraper`: 5 pages × 200 = 1,000 reviews; more available
- Bank (Chase), airline (Delta), retailer (Walmart) apps all return reviews
- Fields: score, text, datetime, thumbsUp, versions, developer reply, UUID

### Why it is off the list (verified)
- Google has **no public reviews API**; the library imitates the website and calls `/_/PlayStoreUi/data/batchexecute`
- `robots.txt`: `Disallow: /_` (covers that endpoint) and `Disallow: /store/getreviews`
- Google Terms prohibit "using automated means to access content … in violation of the machine-readable instructions on our web pages (for example, robots.txt …)"
- → using the library breaks Google's terms

### Legitimate alternative
- **Google Play Developer API** returns reviews for apps **you own**. A client with an app can grant access to its own reviews

---

## Apple App Store
*not recommended (legal)*
Probe: [`probes/apple_appstore.py`](../probes/apple_appstore.py) · Raw output: [`results/apple_appstore.txt`](../results/apple_appstore.txt)

### What works technically (verified)
- Public RSS feed; `robots.txt` allows it
- Cap: pages 1–10 × 50; page 11 → HTTP 400. For WhatsApp that is only **~7 days** of reviews
- us / gb / de / jp return different reviews (0 overlap)
- Intermittent: `page=1` once returned 0 while pages 2–10 returned 50; `sources/appstore.py` stops at the first empty page

### Why it is off the list (verified, Apple Media Services Terms)
- "You may not use any software, device, automated process … to scrape, copy, or perform measurement, analysis, or monitoring of, any portion of the Content or Services."
- "you may not use the Services, Content, or any outputs … to train, fine-tune, or improve any artificial intelligence model"
- → automated collection **and** model training are both prohibited

### Legitimate alternative
- **App Store Connect API** returns customer reviews for apps **you own**. A client with an app can grant access to its own reviews
