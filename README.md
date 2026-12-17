# Review Data Sources

## Apple App Store (RSS)
- **Rolling window** — only the most recent ~500 reviews per app, per storefront
- No backfill possible; older reviews are gone for good
- Public feed, no key, no login, no blocking
- Fields: rating, title, body, timestamp, app version, helpful votes, stable ID
- All values are strings nested under `.label`; content-type is `text/javascript`
- Cap is per storefront → loop countries to multiply volume
- **Use for: freshness + multilingual**

## Google Play (`google-play-scraper`)
- **Deep pagination** — continuation tokens, far past Apple's cap
- Only verified source with real historical backfill
- Unofficial endpoint; breaks when Google changes things → pin the library
- Fields: score (int), text, `datetime`, thumbsUp, versions, dev reply, UUID
- No title field; `replyContent`/`repliedAt`/`reviewCreatedVersion` can be null
- **Use for: volume + history. Core of pipeline.**

## Trustpilot
- **Blocked** — AWS WAF JS challenge, HTTP 403, no data served
- Access control, not a parser bug; bypassing violates ToS
- Would have been ideal for cross-industry coverage
- Official Business/Partner API is the only legitimate route
- **Rejected**