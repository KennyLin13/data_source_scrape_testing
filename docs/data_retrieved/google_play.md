# Google Play: not recommended (legal)
Probe: [`probes/google_play.py`](../../probes/google_play.py) · Raw output: [`results/google_play.txt`](../../results/google_play.txt)

## What works technically (verified)
- `google-play-scraper`: 5 pages × 200 = 1,000 reviews; more available
- Bank (Chase), airline (Delta), retailer (Walmart) apps all return reviews
- Fields: score, text, datetime, thumbsUp, versions, developer reply, UUID

## Why it is off the list (verified)
- Google has **no public reviews API**; the library imitates the website and calls `/_/PlayStoreUi/data/batchexecute`
- `robots.txt`: `Disallow: /_` (covers that endpoint) and `Disallow: /store/getreviews`
- Google Terms prohibit "using automated means to access content … in violation of the machine-readable instructions on our web pages (for example, robots.txt …)"
- → using the library breaks Google's terms

## Legitimate alternative
- **Google Play Developer API** returns reviews for apps **you own**. A client with an app can grant access to its own reviews
