# Ingestion framework

Collects raw reviews from any source that is plugged in.

| Source | Status | Targets |
|---|---|---|
| Okendo | On | 6 brands, 5 pages (500 reviews) each per run |
| Feefo | On, not yet cleared with Feefo: their API docs ask anyone self-hosting reviews to contact them first | 2 merchants, 5 pages (500 records) each per run |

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
2. Add a `[[jobs]]` entry to `config/ingestion.toml` with `enabled = true`.

## Running (from the repo root)
```bash
source myenv/bin/activate
cd data_ingestion
pip install -r requirements.txt
python -m ingestion list          # sources available
python -m ingestion run           # run enabled jobs
```

Output goes to `data/raw/<source>/<target>/<run>.jsonl`, one untouched review per
line. `data/` is not in git, since reviews can contain personal data.

## Good to know
- Later runs skip reviews already collected. Edited reviews are collected again from Feefo, but not from Okendo.
- Feefo gives one record per customer feedback, which can hold a service review and several product reviews.
- Feefo returns only the last 12 months unless `since_period = "all"`.
- `max_pages` always counts from the newest page. For a full history, set it to `0`.
- A run that fails partway keeps what it collected; the next run fills the gap.
- robots.txt is checked automatically. Terms of service are not: check those before enabling a job.
