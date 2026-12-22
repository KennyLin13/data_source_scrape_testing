# probes/openfda.py
"""openFDA medical device adverse event reports (MAUDE). CC0 licence, no key
needed (low rate limit without one). Free-text narratives about devices."""
import datetime, time
from probes.common import get, section, dump, quote_terms, PAUSE

NAME = "openfda"
API = "https://api.fda.gov/device/event.json"


def main():
    section("Licence")
    quote_terms("https://open.fda.gov/terms/", ["CC0 1.0", "even for commercial purposes"], 2, 120)
    time.sleep(PAUSE)

    since = (datetime.date.today() - datetime.timedelta(days=60)).strftime("%Y%m%d")
    today = datetime.date.today().strftime("%Y%m%d")
    section(f"Reports received in the last 60 days ({since}-{today})")
    d = get(API, params={"search": f"date_received:[{since} TO {today}]", "limit": 3}).json()
    print("total:", d.get("meta", {}).get("results", {}).get("total"), "last_updated:", d.get("meta", {}).get("last_updated"))
    time.sleep(PAUSE)

    section("Consumer device example: insulin pumps, last 60 days")
    d = get(API, params={"search": f'device.generic_name:"insulin pump" AND date_received:[{since} TO {today}] AND _exists_:mdr_text', "limit": 1}).json()
    print("total:", d.get("meta", {}).get("results", {}).get("total"))
    r = (d.get("results") or [{}])[0]
    dump("Sample report (trimmed)", {
        "date_received": r.get("date_received"),
        "brand": [x.get("brand_name") for x in r.get("device", [])],
        "event_type": r.get("event_type"),
        "text": [t.get("text", "")[:400] for t in r.get("mdr_text", [])]}, 1500)


if __name__ == "__main__":
    main()
