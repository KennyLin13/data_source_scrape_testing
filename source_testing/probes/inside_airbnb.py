# probes/inside_airbnb.py
"""Inside Airbnb: per-city Airbnb review dumps, refreshed ~quarterly, CC BY 4.0.
Services/hospitality reviews with dates and listing IDs (no per-review stars)."""
import csv, gzip, io, re, time
from probes.common import get, section, quote_terms, PAUSE

NAME = "inside_airbnb"


def main():
    section("Licence and refresh cadence")
    quote_terms("https://insideairbnb.com/get-the-data/", ["quarterly datasets", "CC BY 4.0"], 2, 100)
    time.sleep(PAUSE)

    section("Available review files")
    page = get("https://insideairbnb.com/get-the-data/").text
    files = sorted(set(re.findall(r'https://data\.insideairbnb\.com/[^"]+/reviews\.csv\.gz', page)))
    dates = sorted({re.search(r"/(\d{4}-\d{2}-\d{2})/", f).group(1) for f in files})
    print("cities_with_reviews_csv:", len(files), "snapshot_dates:", dates[0], "->", dates[-1])
    time.sleep(PAUSE)

    url = next(f for f in files if "/albany/" in f)
    section(f"Download one small city: {url}")
    r = get(url)
    rows = list(csv.DictReader(io.StringIO(gzip.decompress(r.content).decode("utf-8"))))
    ds = sorted(x["date"] for x in rows)
    print("size_bytes:", len(r.content), "reviews:", len(rows), "date_range:", ds[0], "->", ds[-1])
    print("columns:", list(rows[0].keys()))
    print("sample:", {k: rows[-1][k][:300] for k in rows[-1]})


if __name__ == "__main__":
    main()
