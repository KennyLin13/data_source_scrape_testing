# Commercial source candidates

Which sources could add mainstream brands, retail, travel, finance and telecom? Checked on
2026-12-23 by reading each provider's documentation and calling its API without a key.
**Nothing here has been added to the pipeline**, except where marked.

Two separate questions are asked of every source:
- **Can we reach it?** Does the data come back when we ask for it?
- **May we keep it?** Is there an appropriate basis to collect *and store* it?

A source is only ready when both answers are yes. This is a reading of published terms, not legal advice.

## Recommendation
1. **Ask Trustpilot for Data Solutions access.** It is the closest match to every requirement.
2. **Ask Yelp for a quote for Yelp Insights** as the complement for physical locations.
3. **Use the US government complaint data now** for finance, vehicles and household brands. It has been tested but is not part of the pipeline.
4. **Ask clients to share their own reviews** when there is a client: this gives the clearest permission.

## Candidates

| Source | Covers | Can we reach it? | May we keep it? | Status |
|---|---|---|---|---|
| **Trustpilot Data Solutions** (Insights API) | Companies in all industries and countries | **Not yet.** Needs a key; there is a waitlist. Without a key: 403 | **Likely, under contract.** The docs describe storing reviews, if deletions are copied every 28 days. AI training terms not found | **Request access** |
| **Yelp Insights** (Premium) | Physical locations: restaurants, shops, services | **Not yet.** Needs a contract | **Set by contract.** Sold for "B2B purposes and internal analysis". Storage and AI training must be agreed | **Request quote** |
| **Booking.com Demand API** | Hotels and other stays | **Not yet.** Partners only. Without a key: 401 | **Unknown.** No storage terms found | Only if a partnership is realistic |
| **Clients' own reviews** (Google Business Profile, Google Play, App Store, Bazaarvoice) | Whichever companies are clients | **Only with each client's authorisation** | **Clearest basis for the client's own data**, but each platform's rules still apply | Use when there is a client |
| **NHTSA** | Car brands: Honda, Toyota, Ford, Tesla | **Yes**, tested, updated daily | **Yes, as far as found**: public US government data | Tested, not in the pipeline |
| **SaferProducts.gov** | Household brands: Samsung, GE, LG, Whirlpool, Bosch | **Yes**, tested, live | **Yes, as far as found**: offered as a public download | Tested, not in the pipeline |
| **CFPB** | Banks and lenders: Wells Fargo, PayPal, Capital One | **Archive only.** The live version no longer has the text (ends August 2026) | **Yes**: free to "use, analyze, and build on" | Tested, not in the pipeline |
| **REVIEWS.io** | Telecom, delivery, energy, airlines, retail | **Yes**, tested, live, no key | **Unclear.** Commercial and AI use not addressed; see [personal information](../../data_cleaning/README.md#personal-information-in-reviewsio) | Already in the pipeline |

The government sources are complaints without star ratings, so they show criticism but not
satisfaction. No openly licensed source of telecom or airline reviews was found: those industries
depend on REVIEWS.io or a licence.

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
