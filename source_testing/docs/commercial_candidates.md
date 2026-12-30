# Commercial source candidates

Which sources could add mainstream brands, retail, travel, finance and telecom? Checked on 2026-12-23.

A free source had to pass **all five** tests:
1. Real customer reviews with ratings, not only complaints
2. In English
3. Well-known companies, with enough reviews of each to be useful
4. Reachable again and again without a key, trial or payment, through an API or by reading its web pages
5. Nothing in its terms or `robots.txt` that forbids collecting or commercial use

## Passed

| Source | Companies | Why it passes |
|---|---|---|
| [**REVIEWS.io**](data_retrieved.md#reviewsio) | Retail, home, supermarkets, food, delivery, travel, telecom, energy, insurance | About 263,000 reviews of 146 large companies ([how they were chosen](data_retrieved.md#reviewsio)). Its docs say store reviews work without a key |
| [**WordPress.org plugin reviews**](data_retrieved.md#wordpressorg-plugin-reviews) | Google, PayPal, Facebook, Mailchimp, Stripe, Square, Cloudflare, WooCommerce | 109,529 reviews of 30 plugins; 38,602 can be collected, read from the web pages. No ban found |
| [**Firefox add-on reviews**](data_retrieved.md#firefox-add-on-reviews) | LastPass, Bitwarden, Proton, Capital One, Rakuten, Norton, Grammarly, Zoom | 34,064 written reviews of 37 products. Creative Commons BY-SA: give credit, and share published adaptations under the same licence |
| [**Global Journeys**](new_candidates.md#global-journeys) | Trafalgar, APT, Intrepid, Viking, Princess | 10,264 tour and cruise reviews, read from the web pages. No ban found. Almost all positive |

## Did not pass

More rejected sites are in the [second round](new_candidates.md#did-not-pass).

| Source | Fails on |
|---|---|
| [Mangrove](data_retrieved.md#mangrove) | **3.** 9,159 English reviews, but only about 20 for the biggest chain |
| [SaferProducts.gov](data_retrieved.md#saferproductsgov), [NHTSA](data_retrieved.md#nhtsa-vehicle-complaints) | **1.** Complaints without ratings |
| [CFPB archive](datasets.md) | **1, 4.** Complaints without ratings; ends August 2026 |
| REVIEWS.io *product* reviews | **5.** Up to 302,826 per shop (Weird Fish), but most of the shops checked (Weird Fish, Trespass, Phase Eight, Euro Car Parts, Rohan, ASUS) forbid copying or commercial use of their site content |
| Skytrax (airlinequality.com) | **4.** Closed; its airline reviews were deleted |
| Sleeping in Airports | **3.** Only about 50–160 reviews per airport |
| GNOME software ratings (ODRS) | **3.** Linux desktop users only |
| Argos, John Lewis, Screwfix, Target, Richer Sounds, PowerReviews, Loox | **5.** Terms ban scraping or commercial use |
| Boots, Currys, AO, Home Depot, Newegg, Wickes, Judge.me, Stamped | **4.** Block automated visits (403) |
| Sitejabber, ProductReview.com.au, PissedConsumer, Smart Money People, WalletHub, Bankrate, WhistleOut, DealerRater, Hostelworld | **5.** Terms ban scraping or commercial use |
| [Booking.com review dataset](https://huggingface.co/datasets/Booking-com/accommodation-reviews) | **5.** Non-commercial use only |
| [Copies of Amazon, TripAdvisor, Trustpilot or Play Store reviews](datasets.md#review-datasets-by-other-researchers-zenodo-hugging-face-kaggle) | **5.** The uploader does not own them |

## Need a contract, key or partnership

| Source | Covers | Can we reach it? | May we keep it? |
|---|---|---|---|
| **Trustpilot Data Solutions** (Insights API) | Companies in all industries and countries | **Not yet.** Needs a key; there is a waitlist. Without a key: 403 | **Likely, under contract.** The docs describe storing reviews, if deletions are copied every 28 days. AI training terms not found |
| **Yelp Insights** (Premium) | Physical locations: restaurants, shops, services | **Not yet.** Needs a contract | **Set by contract.** Sold for "B2B purposes and internal analysis" |
| **Booking.com Demand API** | Hotels and other stays | **Not yet.** Partners only. Without a key: 401 | **Unknown.** No storage terms found |
| **Clients' own reviews** (Google Business Profile, Google Play, App Store, Bazaarvoice) | Whichever companies are clients | **Only with each client's authorisation** | **Clearest basis for the client's own data**, but each platform's rules still apply |

### Trustpilot Data Solutions
- **What we would get:** "access to all the service reviews for a Business Unit", with stars, title, text, language, dates and a verified flag. The documented response has **no reviewer name**.
- **Finding companies:** by web domain, category or country. Company details include the number of reviews per star, so the real rating distribution is known.
- **Repeatable:** reviews can be filtered by start and end date.
- **Still to ask:** price, how long we may keep the data, whether model training is allowed, and a trial key to check the data before integrating.
- The cheaper Display API gives only the 5 latest reviews, which is not enough.
- Docs: [getting started](https://developers.trustpilot.com/data-solutions-get-started) · [API](https://developers.trustpilot.com/data-solutions-api) · [how-to](https://developers.trustpilot.com/data-solutions-how-to)

### Yelp Insights
- **What we would get:** full review text, rating, date and business ID. The API gives the 200 most recent reviews of a location; the feed is a full file, daily or monthly.
- **Personal data:** the review records include the reviewer's display name, user ID and photo. These would have to be dropped.
- **Price:** advertised from $0.08 per location; the real price is by quote.
- **Still to ask:** storage period, model training, and coverage of the brands we want.
- The ordinary Yelp Places API does **not** work for us: short excerpts only, 24-hour storage, and "Analysis is not permitted".
- Docs: [pricing](https://business.yelp.com/data/resources/pricing/) · [overview](https://docs.developer.yelp.com/docs/yelp-insights) · [fields](https://docs.developer.yelp.com/docs/insights-data-dictionary) · [Places FAQ](https://docs.developer.yelp.com/docs/places-faq)

### Booking.com
Text reviews per property, filterable by last change, up to 100 rows per page and 100 properties per call.
Needs an affiliate ID and token. [Docs](https://developers.booking.com/demand/docs/open-api/demand-api/accommodations/accommodations/reviews)

## Technically possible, but not for us

| Source | Why not |
|---|---|
| Expedia Rapid | Guest reviews may be stored for 48 hours at most. A related Expedia API's terms also bar use in other AI models ([docs](https://developers.expediagroup.com/docs/products/rapid/lodging/content/guest-reviews), [terms](https://developers.expediagroup.com/xap-apis/api/resources/terms-and-conditions)) |
| Google Places | Copying and saving user reviews is prohibited ([policy](https://developers.google.com/maps/documentation/places/web-service/policies)) |
| Amazon Customer Feedback API | Sellers only, and gives review topics instead of review text ([docs](https://developer-docs.amazon.com/sp-api/docs/customer-feedback-api)) |
| FCC complaints (US telecom) | Free to use, but no complaint text and no company name ([data](https://opendata.fcc.gov/api/views/3xyp-aqkj.json)) |
| Ofcom (UK telecom) | Only complaint totals per company |
| UK Financial Ombudsman | Decisions written by the ombudsman, not customers; no reuse licence found |
