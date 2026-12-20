# Trusted Shops ➕ *new*
Probe: [`probes/trusted_shops.py`](../../probes/trusted_shops.py) · Raw output: [`results/trusted_shops.txt`](../../results/trusted_shops.txt)

**What it is:** European review platform for online shops; each review rates **DELIVERY, GOODS and SERVICE** separately.

## Verified
- Public REST API (`api.trustedshops.com/rest/public/v2/shops/{tsId}/…`) answers **without a key**; `robots.txt` allows it
- **Coverage**: 14,384 member shops in the German sitemap alone (sitemaps exist for 17 countries)
- **Volume**: 24 / 25 random shops have reviews; median 713, max 75,316 (reuter.de)
- Platform terms (German) contain no scraping / crawler clause

## The catch (verified)
- The API **ignores `page`, `size`, `startDate` and `endDate`**: every request returns the same **10 newest reviews**
- Text: 4 / 10 and 7 / 10 reviews had a comment; the rest are ratings only
- So collection = poll each shop regularly and keep new reviews. Busy shops (reuter.de ≈ 33 reviews / day) would still be under-sampled

**Use for: backup / European shop-service signal; too shallow to be primary.**
