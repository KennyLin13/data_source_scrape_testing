# 🟡 Endpoint confirmed, no data retrieved
The official API exists and answered, but needs a key, payment or approval.
Probes: [`probes/bestbuy.py`](../probes/bestbuy.py), [`probes/restricted_sites.py`](../probes/restricted_sites.py) · Raw output in [`results/`](../results/)

## Best Buy
- `/v1/reviews` → 403 *"We were unable to locate your API Key."*
- Official docs page does **not** mention a Reviews API or `/v1/reviews`; it only shows `customerReviewAverage` / `customerReviewCount` on products
- With the `bestbuy` npm wrapper dropping reviews, review **text** is probably gone
- **Next step (cheap)**: free key from developer.bestbuy.com → `BESTBUY_API_KEY=… python -m probes.run_all bestbuy`

## Google Places
- Docs (quoted): "A maximum of 5 reviews can be returned" per place; API 403 without key
- **Rejected: too few reviews per business**

## Yelp
- Terms (quoted): "Use any robot, spider … to access, retrieve, copy, scrape …" is prohibited
- Docs (quoted): "Three review excerpts … of approximately 160 characters each"; API 400 without auth
- **Rejected**

## TripAdvisor
- Terms (quoted): bans "any robot, spider, scraper or other automated means"
- API 401 without key; 5-reviews-per-location limit *not verified* (docs site robots-blocked)
- **Rejected**

## Etsy
- API 403: key required (`keystring:shared_secret`); API terms page returned 403 *(not verified)*
- **Not pursued:** narrow category

## Bazaarvoice
- Powers reviews on Target, Home Depot, Sephora and others
- API: "The passKey provided is invalid" without a client key
- Keys are issued to retailers for their own sites; reusing one embedded in a store page is not a permitted route
- **Rejected**

## Reddit
- Terms (quoted): Data API use "for commercial purposes … or for any use that is not expressly permitted" needs a separate agreement
- `robots.txt` disallows generic agents; API → 403; no ratings
- **Rejected**

## eBay
- Terms (quoted): may not "use any robot, spider, scraper, data mining tools …"
- `robots.txt` disallows product-review pages; Browse API → 403 without OAuth
- **Rejected**

## Trustpilot
- Terms (quoted): covers access "through use of automated technologies such as AI agents or screen scrapers"
- `robots.txt` disallows review pages; earlier test hit an AWS WAF challenge; API → 403
- **Rejected** (official Business/Partner API is the only legitimate route)

## CPSC SaferProducts
- Incidents API → 401 (credentials required). Recalls API works but recalls are not consumer reviews
- Not needed: the site also offers the [whole database as a download](data_retrieved.md#saferproductsgov)
