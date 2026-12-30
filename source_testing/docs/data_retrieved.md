# ✅ Data retrieved
Sources we pulled real reviews / complaints from ourselves, in the same order as the README table.
Raw output for each is in [`results/`](../results/).

**Contents:** [Reviews.io](#reviewsio) · [WordPress.org plugin reviews](#wordpressorg-plugin-reviews) · [Firefox add-on reviews](#firefox-add-on-reviews) · [Mangrove](#mangrove) · [SaferProducts.gov](#saferproductsgov) · [Feefo](#feefo) · [Okendo](#okendo) · [Inside Airbnb](#inside-airbnb) · [NHTSA vehicle complaints](#nhtsa-vehicle-complaints) · [Trusted Shops](#trusted-shops) · [openFDA device reports](#openfda-device-reports) · [Bluesky](#bluesky) · [CFPB complaints (live API)](#cfpb-complaints-live-api) · [Steam](#steam) · [Google Play](#google-play) · [Apple App Store](#apple-app-store)

---

## Reviews.io
*recommended; retested 2026-12-23*
Probe: [`probes/reviews_io.py`](../probes/reviews_io.py) · Raw output: [`results/reviews_io.txt`](../results/reviews_io.txt)

**What it is:** review platform where customers rate large companies, mostly on their service. Already in the pipeline.

### Verified
- **No key needed.** The [docs](https://developer.reviews.io/reference/899f58c2c4431ec1000ec59a38b2916b.md) say `type=store_review` "will work without an apikey"; `robots.txt` allows it
- **Terms**: no scraping or non-commercial clause found. They do ban anything that "harvests or otherwise collects information about others without their express consent", so names and user IDs are dropped
- **Volume**: 127,158 reviews of 47 companies: the 41 already in the collector (117,612) and 6 new ones (9,546). A second round added [8 more companies](new_candidates.md#more-companies-on-reviewsio) (20,036)
- **Extended on 2026-12-29**: 679 listings of well-known brands, plus the 14 tested earlier, were checked. 105 passed (at least 150 reviews, a review in 2026, at most 5 fakes in the newest 100) and are in the [collector's config](../../data_ingestion/config/ingestion.toml), not collected yet. They hold 145,279 reviews (stars 1–5: 79,630 / 4,416 / 3,149 / 10,524 / 47,560), so the 146 companies have about 263,000. Amazon UK, Aviva and Tesco Bank from the earlier rounds were left out for fakes

  | Area | Reviews by company |
  |---|---|
  | Retail and marketplaces | Wowcher 42,851 · StubHub 15,369 · eBay 4,206 · ASOS 2,149 · boohoo 1,804 · Very 1,727 · IKEA 1,644 |
  | Delivery | Yodel 7,027 · Parcelforce 3,066 · Royal Mail 3,015 · DHL 1,663 |
  | Telecom | Vodafone 2,014 · EE 1,368 · BT 839 · Sky 778 |
  | Energy | Octopus Energy 9,934 · British Gas 3,269 |
  | Banking and payments | Barclays 1,058 · PayPal 528 · **Tesco Bank 589** (new) |
  | Insurance and roadside | **RAC 3,134 · The AA 2,148 · esure 1,928 · Saga 1,065 · Aviva 682** (all new) |
  | Travel | easyJet 402 · British Airways 308 · TUI 160 |

- **Stars**: 50,971 × 1 · 2,095 × 2 · 2,316 × 3 · 10,639 × 4 · 61,137 × 5
- **Text**: all 1,410 newest reviews read had text; 1,381 were in English (98%)
- **Live**: 38 of the 47 companies had a new review in the last 60 days. **Paging works**: no overlap between pages 1 and 2

### Caveats
- **Lopsided**: Wowcher, StubHub and Octopus Energy hold 84% of the 5-star reviews; most other companies are mostly 1 star, because unhappy customers post on their own
- Few neutral reviews (2% have 3 stars), and few reviews of airlines
- Some pages are full of adverts posted as reviews (Currys, Samsung, so both are left out). The cleaning step removes most adverts on other pages, not all

**Use for: main source. Service reviews of large companies, without reviewer names.**

---

## WordPress.org plugin reviews
➕ *new, 2026-12-23; extended 2026-12-30*
Probe: [`probes/wordpress_org.py`](../probes/wordpress_org.py) · Raw output: [`results/wordpress_org.txt`](../results/wordpress_org.txt)

**What it is:** star ratings and reviews of website plugins, many made by large companies. Read from the public web pages, not an API.

### Verified
- `robots.txt` allows the review pages; no scraping ban in the forum guidelines or privacy page
- **Volume**: 109,529 reviews of 30 plugins
  - First 12: Yoast SEO 27,830 · Elementor 7,348 · Wordfence 5,084 · WooCommerce 4,844 · Jetpack 2,419 · Google Site Kit 1,022 · Mailchimp 727 · PayPal 601 · Facebook 483 · Stripe 238 · HubSpot 207 · Klaviyo 24
  - Added 2026-12-30: WPForms 14,413 · UpdraftPlus 8,799 · Rank Math 7,551 · Smush 6,054 · All in One SEO 5,264 · CookieYes 3,242 · MonsterInsights 3,164 · LiteSpeed 2,787 · The Events Calendar 2,470 · MailPoet 1,439 · Akismet 1,187 · OptinMonster 823 · SiteGround 643 · Google for WooCommerce 272 · WooPayments 185 · Cloudflare 181 · Square 121 · Constant Contact 107
- **Can be collected**: 38,602, because the site shows at most 49 pages of 30 for each star level of a plugin
- **Stars**: 6,679 × 1 · 1,197 × 2 · 1,342 × 3 · 3,255 × 4 · 97,056 × 5. PayPal (289 of 601) and Facebook (316 of 483) have many 1-star reviews
- **Text**: 89 of the 90 newest reviews opened had text; 80 were in English
- **Quality** (100 reviews of the first 12 plugins read one by one, 20 per star level): 96 looked genuine, 94 matched their stars, 88 named something specific
- **Live**: newest review same day. **Paging works**: 30 per page, no overlap between pages 1 and 2, and a filter by stars

### Caveats
- Reviewers are **website owners**, not shoppers
- Mostly positive, and the largest plugins add mainly 5-star reviews
- The products added on 2026-12-30 had a smaller check: 6 reviews each
- The full text needs one page load per review, so collecting is slow: all 38,602 would take about 13 hours
- Pages show the reviewer's name; the probe does not save it. Edited reviews carry a "modified by" note with the name inside the text, which a collector must remove (the probe does)

**Use for: reviews of business software from well-known companies.**

---

## Firefox add-on reviews
➕ *new, 2026-12-23; extended 2026-12-30*
Probe: [`probes/mozilla_addons.py`](../probes/mozilla_addons.py) · Raw output: [`results/mozilla_addons.txt`](../results/mozilla_addons.txt)

**What it is:** star ratings and reviews of browser add-ons on Mozilla's site, including products of large companies.

### Verified
- Mozilla's API answers **without a key**; `robots.txt` allows it; true star totals are included
- **Volume**: 102,033 ratings for 37 products, 34,064 of them with text. About 23,000 are in English with 5 or more words (estimated from samples of about 40 to 130 reviews per product)
- **Written reviews**: LastPass 3,387 · NordVPN 1,155 · Grammarly 1,078 · Kaspersky 998 · 1Password 723 · Evernote 636 · Capital One 635 (two products) · Rakuten 552 · Apple iCloud Passwords 356 · Norton 336 · Zoom 152
- **Added 2026-12-30**: Adblock Plus 3,267 · Bitwarden 3,171 · AdGuard 2,184 · Ghostery 2,050 · LanguageTool 2,025 · Proton 1,640 (two products) · RoboForm 1,358 · Windscribe 1,332 · Awesome Screenshot 1,100 · MetaMask 974 · DeepL 520 · Keeper 400 · NordPass 392 · Web of Trust 307 · Momentum 265 · Ecosia 245 · Keepa 220 · Private Internet Access 201
- **Tested and left out** (fewer than 140 usable reviews, or under 40% usable): Browsec, Avast, AVG, CyberGhost, Startpage, Wappalyzer, Coupert, Trusted Shops, AdGuard VPN
- **Positive and negative**: 12,102 × 1 · 2,874 × 2 · 3,919 × 3 · 10,812 × 4 · 72,326 × 5
- **Live**: newest review same day. **English**: 665 of the 781 newest longer reviews (85%)
- **Quality** (100 reviews of the first products read one by one, 20 per star level, PayPal Honey still included): 97 looked genuine, 95 matched their stars, 81 named something specific
- **Licence** (site footer, quoted): "Except where otherwise noted, content on this site is licensed under the Creative Commons Attribution Share-Alike License v3.0 or any later version". Mozilla's [terms](https://www.mozilla.org/en-US/about/legal/terms/mozilla/) say the footer shows the licence that applies, and that people must license what they submit "in a manner that is compatible" with the site

### Caveats
- **Share-alike**: credit is required, and published adaptations must carry the same licence
- About the companies' browser products, not their other services
- **Mostly old**: for the first 18 products, about 64% are from before 2022 and 16% from 2024 or later, so many describe older versions
- **PayPal Honey was removed**: its listing says it leaves Firefox on December 30, 2026. Capital One Eno's listing gives an end date of September 30, 2026, but it was still online
- Only about a third of ratings have text, and many are short
- Records include the reviewer's name; the probe does not print it, and a collector should not save it

**Use for: English reviews with real star ratings of well-known software and online services.**

---

## Mangrove
➕ *new, 2026-12-23*
Probe: [`probes/mangrove.py`](../probes/mangrove.py) · Raw output: [`results/mangrove.txt`](../results/mangrove.txt)

- Open review database, no key. Terms allow reuse "for any purpose, even commercially"
- 16,998 reviews with stars and text, 9,159 in English (3,449 in the last 12 months), mostly positive
- **Few per company**: McDonald's 20, Starbucks 20, Lidl 9, Hilton 9
- 2,073 of the English reviews are music and book reviews imported from CritiqueBrainz
- The 10 most active people wrote 21% of the English reviews

**Clear to use, but too thin to say anything about a company.**

---

## SaferProducts.gov
➕ *new, 2026-12-23*
Probe: [`probes/saferproducts.py`](../probes/saferproducts.py) · Raw output: [`results/saferproducts.txt`](../results/saferproducts.txt)

**What it is:** US government site where consumers describe products that failed or were unsafe.

### Verified
- The site links to a **download of the whole database** ("Public Database Export"): one 39 MB file, **no key**, updated the same day
- **Volume**: 67,894 consumer reports with text since 2011; 8,331 in the last 12 months; median 87 words
- **Brands**: Samsung 3,424 · Kenmore 2,660 · Frigidaire 2,396 · GE 1,618 · LG 1,437 · Whirlpool 1,246 · Bosch 407 · Fisher Price 336 · Apple 330
- Fields: date, brand, manufacturer, product category and type, description

### Caveats
- **No star ratings, and only problems**, mostly about safety
- Newest report is about 3 weeks old, because reports are published after a delay
- US government publication, but no licence text that spells out commercial use was found
- `robots.txt` does not exist (404), so nothing is disallowed

**Rejected: complaints only.**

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
