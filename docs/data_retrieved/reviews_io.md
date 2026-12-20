# Reviews.io ➕ *new*
Probe: [`probes/reviews_io.py`](../../probes/reviews_io.py) · Raw output: [`results/reviews_io.txt`](../../results/reviews_io.txt)

## Verified
- `api.reviews.io/merchant/reviews?store=…` answers without a key; `robots.txt` allows it; pagination works (no overlap page 0 vs 5)
- Volume: lookfantastic 1,439 · boohoo 1,803 · superdry 253 · gymshark 211 · the body shop 219
- Terms page has no scraping / robot clause

## Caveats
- Low averages (lookfantastic 1.3, gymshark 1.7, boohoo 2.1) and `verified_buyer: "no"` → unclaimed company pages, not merchant-collected reviews
- Official developer API is documented as needing store + API keys → the keyless endpoint is the public widget feed (**grey**)

**Backup only.**
