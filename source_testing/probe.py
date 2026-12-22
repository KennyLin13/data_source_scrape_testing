# probe.py (v3 — Apple + Google Play + Trustpilot)
import json, time, requests
from bs4 import BeautifulSoup

UA_BROWSER = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")


def dump(label, obj):
    print(f"\n===== {label} =====")
    print(json.dumps(obj, indent=2, default=str)[:4000])


def safe(label, fn):
    """Run a probe; never let one source break the whole run."""
    try:
        fn()
    except Exception as e:
        print(f"\n===== {label} FAILED =====\n{type(e).__name__}: {e}")


def get_json(url, **kw):
    """Fetch and report honestly when the body isn't JSON."""
    r = requests.get(url, timeout=20, **kw)
    ct = r.headers.get("content-type", "")
    print(f"[{url[:70]}...] status={r.status_code} content-type={ct}")
    if "json" not in ct.lower() and "javascript" not in ct.lower():
        print("NON-JSON BODY (first 500 chars):")
        print(r.text[:500])
        raise ValueError(f"expected JSON, got {ct} (status {r.status_code})")
    return r.json()


# ---------- 1. Apple App Store (official RSS feed) ----------
def probe_apple():
    app_id = "310633997"  # WhatsApp
    u = ("https://itunes.apple.com/us/rss/customerreviews/page=1/"
         f"id={app_id}/sortby=mostrecent/json")
    data = get_json(u, headers={"User-Agent": "probe/0.1"})
    entries = data.get("feed", {}).get("entry", [])
    print("entries_on_page:", len(entries), "(entry[0] is app metadata)")
    reviews = [e for e in entries if "im:rating" in e]
    print("actual_reviews:", len(reviews))
    if reviews:
        dump("APPLE first review", reviews[0])
        print("APPLE field keys:", sorted(reviews[0].keys()))


# ---------- 2. Google Play ----------
def probe_gplay():
    from google_play_scraper import reviews, Sort
    batch, token = reviews("com.whatsapp", lang="en", country="us",
                           sort=Sort.NEWEST, count=2)
    print("returned:", len(batch), "has_continuation_token:", bool(token))
    if batch:
        dump("GOOGLE_PLAY first review", batch[0])
        print("GPLAY field keys:", sorted(batch[0].keys()))
        print("types:", {k: type(v).__name__ for k, v in batch[0].items()})


# ---------- 3. Trustpilot ----------
def probe_trustpilot():
    r = requests.get("https://www.trustpilot.com/review/amazon.com?page=1",
                     headers={"User-Agent": UA_BROWSER}, timeout=20)
    print("TRUSTPILOT status:", r.status_code, "html_len:", len(r.text))
    tag = BeautifulSoup(r.text, "html.parser").find("script", id="__NEXT_DATA__")
    if not tag:
        print("NO __NEXT_DATA__ — first 500 chars of HTML:")
        print(r.text[:500])
        return
    data = json.loads(tag.string)
    pp = data.get("props", {}).get("pageProps", {})
    print("pageProps keys:", list(pp.keys()))   # reveals where reviews actually live
    revs = pp.get("reviews") or []
    print("reviews_found:", len(revs))
    if revs:
        dump("TRUSTPILOT first review", revs[0])
        print("TRUSTPILOT field keys:", sorted(revs[0].keys()))


if __name__ == "__main__":
    for label, fn in [("APPLE", probe_apple),
                      ("GPLAY", probe_gplay),
                      ("TRUSTPILOT", probe_trustpilot)]:
        safe(label, fn)
        time.sleep(2)   # be polite between sources