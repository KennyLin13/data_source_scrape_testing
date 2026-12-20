# ❌ No permitted route
No API serves review text, and the terms or `robots.txt` bar scraping.
Probe: [`probes/restricted_sites.py`](../probes/restricted_sites.py) · Raw output in [`results/`](../results/)

## Goodreads
- Terms (quoted): bans "any use of data mining, robots, or similar data gathering and extraction tools"
- API page is robots-disallowed (closed to new keys since 2020: *not verified*)

## IMDb
- `robots.txt` disallows review pages *and* the conditions page
- Official datasets (quoted): "for personal and non-commercial use"; contain `title.ratings.tsv` (averages), **no review text**

## Amazon
- No public review API. `robots.txt` allows `/product-reviews/`, but the Conditions of Use page returned 403 → anti-scraping clause *not verified* by us
- Login-wall reports (late 2024) come from vendor blogs *(not verified)*
- See Amazon Reviews 2023 in [datasets](datasets.md)

## Walmart
- `robots.txt` allows `/reviews/product/`, but the terms page served a "Robot or human?" check *(not verified)*
- Official Reviews API docs are for Marketplace sellers *(JS-rendered; not verified)*
