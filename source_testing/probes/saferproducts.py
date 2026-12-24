# probes/saferproducts.py
"""SaferProducts.gov (US Consumer Product Safety Commission): consumers describe
products that failed or were unsafe. The Incidents API needs credentials
(see cpsc_saferproducts), but the site also offers the whole database as one
public download, without a key."""
import collections, csv, datetime, io, statistics, zipfile
from probes.common import get, section, dump, robots_allows, quote_terms

NAME = "saferproducts"
FILE = "https://www.saferproducts.gov/SPDB.zip"
MAKER = "Manufacturer / Importer / Private Labeler Name"


def main():
    section("robots.txt and what the site says about the download")
    robots_allows(FILE)
    quote_terms("https://www.saferproducts.gov/PublicSearch", ["download", "export"], 3, 150)

    section("Download (whole database)")
    r = get(FILE)
    print(f"size_mb={len(r.content) / 1e6:.0f} last_modified={r.headers.get('last-modified')}")
    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
        name = next(n for n in z.namelist() if n.lower().endswith("incidentreports.csv"))
        lines = io.TextIOWrapper(z.open(name), "cp1252", errors="replace")
        next(lines)     # a title line above the header
        rows = [x for x in csv.DictReader(lines) if x["Category of Submitter"] == "Consumer" and x["Incident Description"].strip()]
    dates = [datetime.datetime.strptime(x["Report Date"].split()[0], "%m/%d/%Y").date() for x in rows]
    print(f"consumer_reports_with_text={len(rows)} oldest={min(dates)} newest={max(dates)} "
          f"last_12_months={sum(d >= max(dates) - datetime.timedelta(365) for d in dates)}")
    print("median_words:", statistics.median(len(x["Incident Description"].split()) for x in rows))
    print("brands:", collections.Counter(x["Brand"].strip().title() for x in rows if x["Brand"].strip()).most_common(20))
    print("categories:", collections.Counter(x["Product Category"] for x in rows).most_common(8))

    x = rows[-1]
    dump("Sample report (trimmed)", {k: x[k][:350] for k in ("Report Date", "Product Category", MAKER, "Brand", "Incident Description")})


if __name__ == "__main__":
    main()
