# Feefo ➕ *new*
Probe: [`probes/feefo.py`](../../probes/feefo.py) · Raw output: [`results/feefo.txt`](../../results/feefo.txt)

**What it is:** UK review platform. Merchants invite **verified buyers** to rate the **product and the service separately**.

## Verified
- **Docs**: Feefo's help centre shows plain GET calls with only `merchant_identifier` (quoted in results)
- **No key needed**; `robots.txt` allows `api.feefo.com`
- **Volume**: Cotswold Outdoor: 14,092 reviews (8,969 service ratings, 17,739 product ratings); product pages 1 and 50 both full
- **Services**: Simply Business (insurance): 320 service reviews
- **Text rate**: 18/25 and 24/28 product ratings on two pages had text
- **Fields**: product title, **SKU**, rating 1–5, text, ISO timestamp, `feefoVerified`
- **Coverage**: public sitemap lists **3,760 merchants**. Of 20 random ones all answered, **4 had 0 reviews**, the rest 3 → 7,012 (median ≈ 30): estate agents, travel, finance, retail, wellness, vehicle leasing

## Caveats
- Many big names (Argos, Screwfix, TUI, Direct Line) return *"'Closed' account"* → only current Feefo customers
- UK-centric; volume uneven per merchant; sitemap last modified 2023
- Merchant T&Cs have no scraping clause; no consumer terms page found → **ask Feefo for written OK for commercial / ML use**

**Use for: primary broad product + service source.**
