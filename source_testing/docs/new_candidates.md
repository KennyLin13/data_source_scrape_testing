# Second round of testing

Tested on 2026-12-23. Both sources in the first table were added to the
recommended list on 2026-12-24. On 2026-12-29 seven of the eight companies were added to the collector's config;
Amazon UK was left out because 9 of its newest 100 reviews looked fake. Global Journeys is not in the pipeline.
About 300 sites were looked at in physical products, travel, company services, and apps and media.
Many were dropped early, as soon as their terms showed a ban or the site blocked automated visits.

## Recommended: work, and no ban found

| Source | Covers | Reviews | Strong points | Weak points |
|---|---|---|---|---|
| **8 more companies on REVIEWS.io** | Amazon UK, Tesco, Sainsbury's, Next, Primark, adidas, lastminute.com, Jet2holidays | 20,036 | Household names; same collector, one config line each | Mostly service, not products. Amazon's newest 200 go back to 2024 |
| **Global Journeys** (travel agency) | Tour operators and cruise lines: Trafalgar, APT, Intrepid, G Adventures, Viking, Princess | 10,264 | Long texts (median 76 words), dated, "verified client" badges; scraped from web pages | Almost all positive: 19 one-star reviews. Only Trafalgar and APT have several hundred. Some reviews are about the agency itself |

### More companies on REVIEWS.io
Probe: [`probes/reviews_io_more.py`](../probes/reviews_io_more.py) · Raw output: [`results/reviews_io_more.txt`](../results/reviews_io_more.txt)

| Company | Reviews | 1 / 2 / 3 / 4 / 5 stars | Look like adverts, of the newest read |
|---|---|---|---|
| Amazon UK | 13,493 | 607 / 138 / 245 / 1,427 / 11,076 | 4 of 200 |
| Tesco | 2,210 | 747 / 140 / 119 / 248 / 956 | 3 of 200 |
| Sainsbury's | 1,732 | 992 / 134 / 69 / 117 / 420 | 1 of 200 |
| Next | 1,373 | 445 / 55 / 31 / 143 / 699 | 2 of 200 |
| lastminute.com | 431 | 425 / 2 / 0 / 1 / 3 | 3 of 200 |
| Primark | 406 | 138 / 20 / 28 / 37 / 183 | 2 of 200 |
| adidas | 228 | 93 / 1 / 0 / 3 / 131 | 0 of 200 |
| Jet2holidays | 163 | 121 / 12 / 6 / 5 / 19 | 0 of 163 |
| *H&M: leave out* | 148 | 115 / 7 / 5 / 7 / 14 | 6 of 148 |
| ***Expedia: leave out*** | 75,088 | 249 / 133 / 442 / 16,161 / 58,103 | **192 of 200**, fake support phone numbers |

The advert count is a keyword search, so it is approximate.
Not on REVIEWS.io, or fewer than 50 reviews, under the names tried: Hilton, Marriott, Premier Inn, Emirates, Lufthansa,
Virgin Atlantic, Booking.com, Samsung, Apple, Dyson, Argos, John Lewis, Nike, Asda.

### Global Journeys
Probe: [`probes/global_journeys.py`](../probes/global_journeys.py) · Raw output: [`results/global_journeys.txt`](../results/global_journeys.txt)

- `robots.txt` allows `/reviews`; the [terms](https://www.globaljourneys.com/terms) are booking terms with nothing on scraping, copying or commercial use
- Trafalgar 1,777 · APT 496 · Intrepid 185 · G Adventures 156 · Viking 127 · Princess 89 · Celebrity 30 · Royal Caribbean 22 · Norwegian 16
- 20 reviews per page; all 196 read had text and stars; no overlap between Trafalgar pages 1 and 2; newest review 2026-12-14
- Pages show the reviewer's name; the probe does not save it

## Work, but their terms limit copying

| Source | Reviews | Limit |
|---|---|---|
| Thomann (music and audio shop) | Thousands on popular products: Shure SM58 2,485 written, 427 in English | [Imprint](https://www.thomann.co.uk/compinfo_imprint.html): use "outside the boundaries of copyright law is not permitted without the express permission of Thomann GmbH". It also cut us off after about 12 requests |
| Xero App Store (business apps) | Dext 1,124 · Stripe 403 · GoCardless 204 · PayPal 136 | [Terms](https://www.xero.com/us/about/terms): you must not "copy ... any part of our services" |

Both were tested by reading a few pages. No probe was added.

## Did not pass

| Reason | Sites |
|---|---|
| **Terms ban scraping, copying or commercial use: products** | Costco, Ulta, Zappos, REI, Nike, Next (own site), Lenovo, HP, Samsung, Logitech, Anker, Wayfair, Dunelm, Superdrug, Halfords, Pets at Home, Zooplus, Untappd, Flipkart |
| **Same: travel** | IHG, Accor, Wyndham, Radisson, Trip.com, Kayak, AirlineRatings, TourRadar, DiscoverCars, Hipcamp, Jet2holidays (own site) |
| **Same: services** | BBB, Houzz, Thumbtack, Trustindex, Shopper Approved, ResellerRatings, TrustATrader, Rated People, Uswitch, LendingTree, Credit Karma, SolarReviews |
| **Same: apps and media** | Aptoide, Uptodown, Softonic, CNET Download, Samsung Galaxy Store, Microsoft Edge add-ons, Google Workspace Marketplace, SourceForge, Rotten Tomatoes, TMDB, Flathub |
| **Block automated visits** | Sephora, Chewy, Lowe's, Macy's, Kohl's, B&Q, LEGO, Dyson, Decathlon, Very, Marriott, Hilton, Best Western, Hotels.com, Vrbo, Cruise Critic, Checkatrade, Angi, Care Opinion |
| **`robots.txt` disallows or could not be read** | OpenTable, Zomato, Hyatt, TUI, IMDb |
| **No usable reviews in the page** | Intrepid's own site (stars, no text), WooCommerce.com (5 per product), Scan, Roku, Garmin |
| **Reviews belong to a source already rejected or paused** | Premier Inn (appears to be TripAdvisor), Gear4music and Overclockers (Trustpilot), Andertons (Feefo) |
| **Closed** | NHS hospital reviews |

**Still not covered by any free source found:** hotels, airlines, and physical products from mainstream shops or makers.
