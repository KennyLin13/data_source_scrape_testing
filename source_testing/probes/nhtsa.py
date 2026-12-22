# probes/nhtsa.py
"""NHTSA vehicle safety complaints (US Dept. of Transportation).
Free-text complaint narratives about physical products (cars), per make/model/
year, no key. Bulk flat file claimed to be updated daily."""
import time
from probes.common import get, section, dump, quote_terms, PAUSE

NAME = "nhtsa"
API = "https://api.nhtsa.gov/complaints/complaintsByVehicle"
VEHICLES = [("toyota", "camry", 2022), ("tesla", "MODEL 3", 2023), ("ford", "ESCAPE", 2021)]
# Model names must match NHTSA spelling exactly ("model y" / "f-150" returned 0);
# look them up with /products/vehicle/models?modelYear=&make=&issueType=c
FLAT = "https://static.nhtsa.gov/odi/ffdd/cmpl/FLAT_CMPL.zip"


def main():
    section("Licence / access metadata (data.gov)")
    quote_terms("https://catalog.data.gov/dataset/nhtsas-office-of-defects-investigation-odi-complaints-nhtsa-api",
                ["accessLevel public", "Dataset Last Updated"], 2, 80)
    time.sleep(PAUSE)

    section("Model-name lookup (needed: names must match exactly)")
    d = get("https://api.nhtsa.gov/products/vehicle/models", params={"modelYear": 2023, "make": "tesla", "issueType": "c"}).json()
    print("tesla 2023 models:", [r["model"] for r in d.get("results", [])][:6])
    time.sleep(PAUSE)

    section("Complaints by vehicle")
    sample = None
    for make, model, year in VEHICLES:
        d = get(API, params={"make": make, "model": model, "modelYear": year}).json()
        res = d.get("results", [])
        filed = sorted(r.get("dateComplaintFiled", "") for r in res if r.get("dateComplaintFiled"))
        newest = max(filed, key=lambda s: s[-4:] + s[:5]) if filed else None
        print(f"{year} {make} {model}: complaints={d.get('count')} newest_filed={newest}")
        sample = sample or (res[0] if res else None)
        time.sleep(PAUSE)
    if sample:
        dump("Sample complaint (raw)", sample, 1500)

    section("Bulk flat file (HEAD only)")
    r = get(FLAT, stream=True)
    print("size_bytes:", r.headers.get("content-length"), "last_modified:", r.headers.get("last-modified"))
    r.close()


if __name__ == "__main__":
    main()
