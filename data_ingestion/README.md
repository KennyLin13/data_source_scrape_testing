# Ingestion framework

Collects raw reviews from any source that is plugged in.

| Source | What it holds | Businesses | Collection |
|---|---|---|---|
| Okendo | Product reviews of consumer brands | 42 | **Off** |
| REVIEWS.io | Service reviews of large companies: retail, home, supermarkets, food, delivery, travel, telecom, energy | 146 (41 collected so far) | On |
| Feefo | Service and product reviews: travel, insurance, health, cars | 10 | **Paused** |

**Why two sources are off** (since 2026-12-23, `enabled = false` in the config):
- Okendo's terms ban scraping "without the express prior written consent of Okendo". We don't have that consent, so keep it off.
- Feefo's API docs ask anyone who wants to store reviews in bulk to contact them first. It stays paused until they have explained their conditions.

| File | Job |
|---|---|
| `ingestion/source.py` | `BaseSource`: the three functions every source must write |
| `ingestion/registry.py` | Finds sources in `ingestion/sources/` by name |
| `ingestion/config.py` | Reads and checks `config/ingestion.toml` |
| `ingestion/http_client.py` | Rate limits, retries and robots.txt, shared by all sources |
| `ingestion/pipeline.py` | The page-by-page collection loop |
| `ingestion/storage.py` | Saves raw reviews and remembers which ones we have |

## Adding a source
1. Copy `ingestion/sources/_template.py` to `ingestion/sources/<name>.py` and write its functions:
   - `first_request(target)`: where to start
   - `parse_records(response, target)`: get the reviews out of a page
   - `next_request(response, request, target)`: the next page, or `None` at the end
2. In `config/ingestion.toml`, add a `[[jobs]]` entry with `enabled = true` and list
   its businesses under `[businesses.<name>]`.
3. Add a function for it to `data_cleaning/mappers.py`.

## Adding or removing a business
Add or delete its line in `config/ingestion.toml`. Nothing else is needed: a deleted
business also leaves the database at the next `python -m data_cleaning load`.

## Running (from the repo root)
```bash
source myenv/bin/activate
cd data_ingestion
pip install -r requirements.txt
python -m ingestion list          # sources available
python -m ingestion run           # run enabled jobs
python -m ingestion run --source reviews_io    # only one source
```

Output goes to `data/raw/<source>/<target>/<run>.jsonl`, one review per line,
and `data/raw/runs.jsonl` records what each run did. `data/` is not in git, since reviews can contain personal data.

## Good to know
- Later runs skip reviews already collected. Edited reviews are collected again from Feefo, but not from Okendo.
- Feefo gives one record per customer feedback, which can hold a service review and several product reviews.
- Feefo returns only the last 12 months unless `since_period = "all"`.
- **Low ratings are collected on purpose.** Most reviews are 5 stars, so extra jobs read 1, 2 and 3 stars. The star shares in the data therefore say nothing about how happy a company's customers really are.
- REVIEWS.io's terms forbid collecting information about people, so names are dropped before anything is saved. Okendo and Feefo raw files do contain names; the database does not.
- `max_pages` always counts from the first page. For a full history, set it to `0`.
- A run that fails partway keeps what it collected; the next run fills the gap.
- robots.txt is checked automatically. Terms of service are not: check those before enabling a job.
