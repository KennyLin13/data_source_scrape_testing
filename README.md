# Review Data Sources

Assessment of live sources of customer reviews for a sentiment-analysis pilot.
Goal: find a source with **broad commercial relevance** that can be collected
**repeatedly** through a **practical and permitted** method.

## Recommendation (short)
1. **Google Play: primary source.** Highest verified volume, real pagination, every industry has apps. Caveat: unofficial endpoint.
2. **Apple App Store: second source.** Official public feed, multilingual, same coverage as Google Play. Only ~500 newest reviews per country, so it must be collected on a schedule.
3. **Best Buy: worth one more step.** The only official, permitted *retail product* review API found. Needs a free API key to verify. Not tested yet.
4. **Amazon: not a live source.** Terms forbid automated access and there is no review API. Use the *Amazon Reviews 2023* dataset for development only.

Everything else is rejected for live collection (reasons below).

## Method
- **Docs first:** read each platform's API docs and terms. Anything not tested is marked as a *claim*.
- **Small tests only where permitted:** a few requests per source, 2 s apart, honest User-Agent (`probes/common.py`).
- **Terms forbid scraping → no page fetch.** For those sites the probe only reads `robots.txt` and calls the official API without a key to see what it demands.
- **No getting around blocks:** no browser spoofing, proxies or CAPTCHA solving.
- Raw output of every probe is saved in `results/<source>.txt` (run on 2026-12-19).

```bash
source myenv/bin/activate
pip install -r requirements.txt
python -m probes.run_all            # all probes
python -m probes.run_all steam cfpb # selected probes
BESTBUY_API_KEY=... python -m probes.run_all bestbuy
```

## Comparison

| Source | Route | Verified? | Volume | Ratings / timestamps / IDs | Repeatable | Coverage | Verdict |
|---|---|---|---|---|---|---|---|
| Google Play | Unofficial library | ✅ Retrieved | 1,000 reviews in 5 calls (~10 h of WhatsApp) | ✅ / ✅ / ✅ | ✅ | All industries | **Primary** |
| Apple App Store | Official RSS feed | ✅ Retrieved | 450–500 per app per country | ✅ / ✅ / ✅ | ✅ (must schedule) | All industries | **Secondary** |
| Best Buy | Official API (key) | ⚠️ Endpoint exists, key needed | Claimed | Claimed | Claimed | Electronics, appliances | **Get key, test** |
| Amazon | None permitted | ❌ Not fetched (terms) | — | — | — | Broadest | Dataset only |
| Steam | Official API, no key | ✅ Retrieved | 1.5 M reviews for one game | ✅ / ✅ / ✅ | ✅ | Games only | Reference only |
| CFPB complaints | Official API, CC0 | ✅ Retrieved (no text) | 20 M complaints | No rating; text removed 2026-08 | Metadata only | Financial services | Archive only |
| Walmart | Seller-only API | ❌ Not fetched (terms) | — | — | — | Broad retail | Rejected |
| eBay | No review API | ❌ Not fetched (terms) | — | — | — | Broad | Rejected |
| Yelp | Paid API, 3 excerpts | ⚠️ Key required (400) | 3 × 160 chars per business | Claimed | ✅ | Local business | Rejected |
| TripAdvisor | Keyed API, 5 reviews | ⚠️ Key required (401) | 5 per location | Claimed | ✅ | Travel | Rejected |
| Reddit | OAuth API, non-commercial | ⚠️ Blocked unauth (403) | — | No ratings | — | Broad | Rejected |
| IMDb | Non-commercial datasets | ❌ No review text | — | — | — | Movies | Rejected |
| Goodreads | API closed 2020 | ❌ Not fetched (terms) | — | — | — | Books | Rejected |
| Trustpilot | Business/Partner API | ❌ 403 WAF challenge | — | — | — | Cross-industry | Rejected |

✅ = we retrieved it ourselves · ⚠️ = endpoint confirmed, data not retrieved · ❌ = no permitted route found

---

## Google Play (`google-play-scraper`) — `probes/google_play.py`
- **Deep pagination**: continuation tokens, far past Apple's cap
- **Verified**: 5 pages × 200 = 1,000 reviews; token still returned, so deeper is possible (depth limit not tested)
- WhatsApp gets ~100 reviews/hour → huge volume for popular apps
- **Verified coverage**: bank (Chase), airline (Delta) and retailer (Walmart) apps all returned reviews
- Unofficial endpoint; breaks when Google changes things → pin the library (`requirements.txt`)
- Not an official Google API (the official one only serves your *own* apps) → **permission is a grey area; flag before production**
- Fields: score (int), text, `datetime`, thumbsUp, versions, dev reply, UUID
- No title field; `replyContent`/`repliedAt`/`reviewCreatedVersion` can be null
- **Use for: volume + history. Core of pipeline.**

## Apple App Store (RSS) — `probes/apple_appstore.py`
- **Rolling window**: only the most recent ~500 reviews per app, per storefront
- **Verified**: pages 2–10 return 50 each; page 11 returns HTTP 400 → hard cap confirmed
- For WhatsApp the 500 reviews only reach back **~7 days** → must collect at least weekly or data is lost
- **Quirk (2026-12-19)**: `page=1` returned **0 reviews** while pages 2–10 and the no-page URL returned 50.
  The loop in `sources/appstore.py` stops on an empty page, so it currently collects nothing.
- No backfill possible; older reviews are gone for good
- Public feed, no key, no login, no blocking
- **Verified**: us / gb / de / jp each return different reviews (0 overlap us vs gb) → loop countries to multiply volume
- Fields: rating, title, body, timestamp, app version, helpful votes, stable ID
- All values are strings nested under `.label`; content-type is `text/javascript`
- **Use for: freshness + multilingual**

## Best Buy (official Developer API) — `probes/bestbuy.py`
- Docs list Products, Stores, **Reviews** APIs; free key from developer.bestbuy.com
- **Verified**: `/v1/reviews` answers with 403 `"We were unable to locate your API Key."` → endpoint exists
- **Not verified**: whether it still returns review text. A popular wrapper library (npm `bestbuy` 2.0.0) dropped reviews saying they are "no longer available in the API"
- If it works: official + permitted, product IDs (SKU), ratings, timestamps
- Coverage narrower than app stores (electronics, appliances)
- **Next step: get a key and re-run the probe**

## Amazon — `probes/restricted_sites.py`
- Conditions of Use forbid robots / data mining → **review pages not fetched**
- `robots.txt` allows `/product-reviews/` for generic agents, but terms override that
- Product Advertising API does not return review text (claim)
- Reports say full review pages need sign-in since late 2024; logged-out visitors see ~8 top reviews (claim, vendor blogs)
- *Amazon Reviews 2023* (McAuley Lab, Hugging Face): huge historical dataset; maintainers assign **no licence** and describe it as research use → OK for experiments, check before commercial use
- **Rejected as live source; dataset for development**

## Steam (official reviews API) — `probes/steam.py`  ➕ *added*
- `IUserReviewsService/GetAppReviews`: official, documented, **no key**
- Old `store.steampowered.com/appreviews/` URL now redirects to the store homepage → **retired**
- **Verified**: cursor pagination, 3 pages × 20, all unique; CS2 alone has 1.5 M reviews
- Rich fields: thumbs up/down, playtime, helpful votes, purchase/refund flags
- Odd: Dota 2 (570) returned only 2 reviews → test several apps
- **Gaming only → reference / benchmark, not primary**

## CFPB Consumer Complaint Database — `probes/cfpb.py`  ➕ *added*
- Why I tested it: official US government API, **CC0 licence**, ~20 M complaints, daily updates, every major bank / lender / credit bureau → strong fit for "recurring complaints" in financial services
- **Verified**: API works with no key; fields: company, product, issue, sub-issue, company response, timely, dates
- **Verified**: **no complaint text** in any record, even ones from before Aug 2026
- Reason: the CFPB **stopped publishing narratives on 2026-08-14**; past narratives moved to a FOIA archive (Dec 2011 – Aug 2026)
- No star rating; complaints are negative by nature
- **Live API = structured metadata only. Narratives archive = useful historical text dataset for finance clients.**

## Walmart
- Terms forbid automated access → not fetched (`robots.txt` does allow `/reviews/product/`)
- Official Reviews API is for **Marketplace sellers** about their own items, not public reviews
- **Rejected**

## eBay
- `robots.txt` **disallows** product-review pages; terms forbid scraping
- Official APIs (Browse, Catalog, Feedback) give listings and seller feedback, not product review text
- Unauthenticated Browse API call → 403 error page
- **Rejected**

## Yelp
- `robots.txt` **disallows** business pages; terms forbid scraping
- **Verified**: Fusion API demands an `Authorization` header (HTTP 400)
- Docs: only **3 review excerpts of ~160 chars** per business; paid plans after trial
- **Rejected: too little text per business**

## TripAdvisor
- Terms forbid scraping
- **Verified**: Content API returns 401 without key
- Docs: **up to 5 most recent reviews per location**, no pagination
- **Rejected: too little volume**

## Reddit
- `robots.txt` **disallows** generic agents; unauthenticated API → 403
- Data API needs OAuth; free tier is **non-commercial**; commercial use needs a separate agreement
- No star ratings (discussion, not reviews)
- **Rejected as primary; maybe later for complaint discovery if licensed**

## IMDb
- `robots.txt` **disallows** review pages; terms forbid scraping
- Official datasets (datasets.imdbws.com) are non-commercial and have **no review text**
- **Rejected**

## Goodreads
- Public API closed to new keys since Dec 2020; terms forbid scraping
- **Rejected**

## Trustpilot — `sources/trustpilot.py`
- **Blocked**: AWS WAF JS challenge, HTTP 403, no data served
- Access control, not a parser bug; bypassing violates ToS
- Would have been ideal for cross-industry coverage
- Official Business/Partner API is the only legitimate route
- **Rejected**

---

## Repo layout
```
probes/            accessibility tests (one per source, run via run_all.py)
  common.py        polite GET, robots.txt check, shared helpers
results/           raw output of each probe run (evidence)
sources/, core/    early prototype collectors (Apple, Google Play, Trustpilot)
probe.py           first combined probe (v3) and probe_output.txt
```

## Sources consulted
- Steam: https://partner.steamgames.com/doc/store/getreviews
- CFPB API: https://cfpb.github.io/ccdb5-api ; narrative change: https://www.consumerfinancemonitor.com/2026/08/18/cfpb-ends-publication-of-consumer-complaint-narratives-and-data-visualizations/ ; archive: https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/
- Best Buy: https://developer.bestbuy.com/documentation ; wrapper change: https://socket.dev/npm/package/bestbuy/diff/2.0.0
- Walmart Reviews API (seller): https://developer.walmart.com/us-marketplace/docs/reviews-api-overview
- Yelp FAQ: https://yelp-developers.readme.io/docs/fusion-faq
- TripAdvisor: https://tripadvisor-content-api.readme.io/reference/getlocationreviews
- eBay Catalog / Feedback: https://developer.ebay.com/api-docs/commerce/feedback/overview.html
- Goodreads API: https://www.goodreads.com/topic/show/21788520-api-deprecation
- Amazon Reviews 2023 licence: https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1
- Amazon login wall (vendor reports): https://www.freecodecamp.org/news/how-to-scrape-amazon-product-reviews-behind-a-login/
