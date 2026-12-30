# probes/mozilla_addons.py
"""Firefox add-on reviews (addons.mozilla.org): star ratings and text for browser
add-ons, including products of well-known software companies. Mozilla's public
API needs no key."""
import time
from langdetect import DetectorFactory, detect
from langdetect.lang_detect_exception import LangDetectException
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE

NAME = "mozilla_addons"
API = "https://addons.mozilla.org/api/v5"
ADDONS = ["wikibuy-for-firefox", "capital-one-eno", "ebates", "grammarly-1", "lastpass-password-manager", "1password-x-password-manager",
          "dashlane", "icloud-passwords", "nordvpn-proxy-extension", "expressvpn", "surfshark-vpn-proxy", "norton-password-manager",
          "kaspersky-protection-2021", "malwarebytes", "evernote-web-clipper", "todoist", "zoom-new-scheduler", "duckduckgo-for-firefox",
          # added 2026-12-30
          "bitwarden-password-manager", "adblock-plus", "ghostery", "languagetool", "adguard-adblocker", "roboform", "proton-pass",
          "screenshot-capture-annotate", "ether-metamask", "windscribe", "proton-vpn-firefox-extension", "keeper-password-manager",
          "deepl-translate", "nordpass-password-management", "momentumdash", "wot-safe-browsing-tool", "private-internet-access-ext",
          "keepa", "ecosia-the-green-search"]


def is_english(text):
    try:
        return detect(text) == "en"
    except LangDetectException:
        return False


def main():
    DetectorFactory.seed = 0
    section("robots.txt and licence")
    robots_allows(f"{API}/ratings/rating/")
    quote_terms("https://addons.mozilla.org/en-US/firefox/", ["Except where otherwise noted"], 1, 160)
    quote_terms("https://www.mozilla.org/en-US/about/legal/terms/mozilla/", ["footer will display", "agree to license it in a manner"], 2, 160)
    time.sleep(PAUSE)

    section("Add-ons of known products")
    sample, found, written, stars, texts = None, 0, 0, [0] * 5, []
    for slug in ADDONS:
        time.sleep(1)
        info = get(f"{API}/addons/addon/{slug}/")
        if info.status_code != 200:
            continue
        time.sleep(1)
        data = get(f"{API}/ratings/rating/", params={"addon": slug, "page_size": 50, "show_grouped_ratings": "true"}).json()
        rows = [r for r in data["results"] if not r["is_developer_reply"]]
        text = [r for r in rows if (r["body"] or "").strip()]
        texts += [r["body"] for r in text]
        found += data["count"]
        written += info.json()["ratings"]["text_count"]
        stars = [n + data["grouped_ratings"][str(i)] for i, n in enumerate(stars, 1)]
        print(f"  {info.json()['name'].get('en-US')}: reviews={data['count']} stars={data.get('grouped_ratings')} "
              f"with_text={info.json()['ratings']['text_count']} newest={rows[0]['created'][:10] if rows else None}")
        sample = sample or (text[0] if text else None)
    print(f"in total: ratings={found} with_text={written} stars_1_to_5={stars}")
    long = [x for x in texts if len(x.split()) >= 5]    # shorter texts are too short to tell the language
    print(f"newest reviews read: {len(texts)}; with 5+ words: {len(long)}; of those in English: {sum(map(is_english, long))}")
    if sample:
        dump("Sample review (no user fields)", {k: sample[k] for k in ("id", "score", "body", "created")}, 900)


if __name__ == "__main__":
    main()
