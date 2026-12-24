# Existing datasets (development & experiments)
Probe: [`probes/datasets.py`](../probes/datasets.py) · Raw output: [`results/datasets.txt`](../results/datasets.txt)
Each file was checked by reading a slice of it (HTTP Range request).

## Amazon Reviews 2023 (McAuley Lab, UCSD, on Hugging Face)
- **Verified**: not gated; 34 category files, 275.4 GB; first record of `Appliances.jsonl` read
- Fields: rating, title, text, asin, parent_asin, user_id, timestamp, helpful_vote, verified_purchase
- Licence: **none**. Maintainers (quoted): "not in a position to assign a license … primarily for research purposes"
- **Experiments only**

## Google Local Reviews 2021 (McAuley Lab, UCSD)
- A one-time snapshot of **Google Maps reviews** collected by researchers (not by Google), split by US state
- **Verified**: `review-Alaska.json.gz` (89 MB) read; fields: rating, text, time, owner response, gmap_id
- Licence: none on the page (citation only); Google's terms still cover the underlying content
- Good services coverage (restaurants, shops, clinics, hotels); **experiments only**

## CFPB complaint narratives archive (2011 → 2026-08-14)
- Page (quoted): "Archive of consumer complaints received December 1, 2011 through August 14, 2026"
- **Verified**: Jul–Aug 2025 export; first 4,033 rows read, **979 had narrative text**
- Banks, lenders, credit bureaus, debt collectors; no star ratings; US government publication

## Yelp Open Dataset
- Page (quoted): "intended for educational use"; download needs a licence form (not done); HF mirror tagged `license:other`
- **Not for a commercial pilot**

## Review datasets by other researchers (Zenodo, Hugging Face, Kaggle)
- Many carry an open licence such as CC BY, for example [TripAdvisor hotel reviews](https://zenodo.org/records/7967494) and [Play Store reviews](https://zenodo.org/records/10823148) (seen in a Zenodo search on 2026-12-23, not downloaded)
- The text was copied from TripAdvisor, Google Play or Amazon. The uploader's licence doesn't give permission on behalf of those sites, and the files are not updated
- **Not recommended for a commercial product**
