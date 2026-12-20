# Steam
Probe: [`probes/steam.py`](../../probes/steam.py) · Raw output: [`results/steam.txt`](../../results/steam.txt)

## Verified
- `IUserReviewsService/GetAppReviews` works without a key; cursor pagination; CS2 has 1.5 M reviews
- Old `store.steampowered.com/appreviews/` URL now redirects to the store homepage (retired)
- `api.steampowered.com/robots.txt` is `Disallow: /`; API terms describe use for "presenting the Steam Data to end users via a web site, software application" registered with a key

## Caveats
- Dota 2 (570) returned only 2 reviews → test several apps
- **Games only**

**Benchmark / reference only.**
