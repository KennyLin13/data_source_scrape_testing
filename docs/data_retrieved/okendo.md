# Okendo ➕ *new: replaces the app stores*
Probe: [`probes/okendo.py`](../../probes/okendo.py) · Raw output: [`results/okendo.txt`](../../results/okendo.txt)

**What it is:** review platform behind thousands of Shopify consumer brands (apparel, beauty, home, jewelry, food …). Each brand's reviews are served by Okendo's **Storefront REST API**, the published interface its on-site widgets use.

## Verified
- **No key needed**: `api.okendo.io/v1/stores/{store_id}/reviews` and `/review_aggregate` answer without authentication
- **Volume** (`review_aggregate`):

  | Brand | Category | Reviews |
  |---|---|---|
  | Skims | Apparel | 325,328 |
  | Rhode | Skincare | 105,901 |
  | Purdy & Figg | Home cleaning | 75,235 |
  | Tula | Skincare | 50,804 |
  | Manly Bands | Jewelry | 29,117 |
  | Osea | Skincare | 28,969 |

- **Deep pagination**: cursor `nextUrl`, 100 per page; 5 pages = 500 unique reviews; `orderBy=date asc` reaches the **oldest reviews (2022-06-29)** → real history, not a rolling window
- **Text**: 500 / 500 reviews had a body
- **Fields**: rating 1–5, title, body, ISO timestamp, product ID + name, `isRecommended`, `isIncentivized`, helpful / unhelpful votes, language, reviewer country, `isVerified` buyer flag, optional reviewer attributes (e.g. age range, skin type)
- **Terms** (Okendo end-user terms, quoted): no access "by any means (automated or otherwise) **other than through our currently available, published interfaces** that are provided by Okendo" → the Storefront API *is* such an interface. No clause on scraping, commercial use or AI found
- **Discovery**: a brand's store ID is on its public homepage; `find_store_id()` reads one page (robots permitting) and checks candidates against the API. 6 of 15 brands tried use Okendo

## Not verified / caveats
- Okendo's docs site returned an empty page during testing, so "public, no authentication" comes from secondary sources (search results). The API behaviour itself is verified
- `api.okendo.io/robots.txt` returned 403 (no rules readable)
- **Products only** (no services); mostly **US DTC brands**, no big-box retailers
- No public brand directory → building a store list takes one homepage request per brand
- Reviewer names and attributes (age range, skin concerns) are **personal data**: drop or pseudonymise before storage
- Individual brands' website terms may add their own restrictions: check before scaling

**Use for: physical consumer products with deep history and full text (the role the app stores were filling).**
