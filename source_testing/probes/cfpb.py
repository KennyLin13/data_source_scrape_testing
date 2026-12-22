# probes/cfpb.py
"""CFPB Consumer Complaint Database (US government, CC0 licence).
API: https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/
Claim to verify: free-text complaint narratives are available. (News reports say
the CFPB stopped publishing narratives on 2026-08-14.)"""
import time
from probes.common import get, section, dump, PAUSE

NAME = "cfpb"
API = "https://www.consumerfinance.gov/data-research/consumer-complaints/search/api/v1/"


def main():
    for label, params in [
        ("Most recent complaints", {"size": 25, "no_aggs": "true", "sort": "created_date_desc"}),
        ("Complaints from before 2026-08-14", {"size": 25, "no_aggs": "true",
                                                "sort": "created_date_desc",
                                                "date_received_max": "2026-08-01"}),
    ]:
        section(label)
        r = get(API, params=params)
        d = r.json()
        hits = d["hits"]["hits"]
        print("total_records:", d["hits"]["total"]["value"], "licence:", d.get("_meta", {}).get("license"),
              "last_updated:", d.get("_meta", {}).get("last_updated"))
        with_text = [h for h in hits if h["_source"].get("complaint_what_happened")]
        print(f"returned={len(hits)} with_narrative_text={len(with_text)}")
        print("fields:", sorted(hits[0]["_source"].keys()))
        time.sleep(PAUSE)
    dump("Sample record (raw)", hits[0]["_source"], 1500)


if __name__ == "__main__":
    main()
