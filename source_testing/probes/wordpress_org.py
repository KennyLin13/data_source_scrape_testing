# probes/wordpress_org.py
"""WordPress.org plugin reviews, read from the public web pages: star ratings and
text for plugins made by well-known companies. No key or account needed."""
import html
import re
import time
from datetime import datetime
from langdetect import DetectorFactory
from probes.common import get, section, dump, robots_allows, quote_terms, PAUSE
from probes.mozilla_addons import is_english

NAME = "wordpress_org"
SITE = "https://wordpress.org/support"
PLUGINS = ["elementor", "woocommerce", "jetpack", "google-site-kit", "woocommerce-paypal-payments", "woocommerce-gateway-stripe",
           "mailchimp-for-woocommerce", "facebook-for-woocommerce", "leadin", "klaviyo", "wordpress-seo", "wordfence",
           # added 2026-12-30
           "wpforms-lite", "updraftplus", "seo-by-rank-math", "wp-smushit", "all-in-one-seo-pack", "cookie-law-info",
           "google-analytics-for-wordpress", "litespeed-cache", "the-events-calendar", "mailpoet", "akismet", "optinmonster",
           "sg-cachepress", "google-listings-and-ads", "woocommerce-payments", "cloudflare", "woocommerce-square", "constant-contact-forms"]
TEXTS_EACH = 3      # review pages opened per plugin


def plain(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment))).strip()


def read_list(page):
    """(url, title, stars) of each review on a list page."""
    return [(url, plain(title), int(stars)) for url, title, stars in re.findall(
        r'class="bbp-topic-permalink" href="([^"]+)">(.*?)<div class=\'wporg-ratings\'[^>]*aria-label=\'(\d) out of 5', page, re.S)]


def read_review(page):
    """Text and date of one review page; the first post is the review."""
    text = re.search(r'<div class="bbp-topic-content">(.*?)</div><!-- \.bbp-topic-content -->', page, re.S)
    date = re.search(r'bbp-topic-post-date"><a [^>]*title="([^"]+)"', page)
    # An edited review carries a "modified by <name>" note: drop it.
    body = re.sub(r'<ul id="bbp-topic-revision-log-\d+".*?</ul>', "", text[1], flags=re.S) if text else ""
    return (plain(body),
            datetime.strptime(date[1], "%B %d, %Y at %I:%M %p").date().isoformat() if date else None)


def main():
    DetectorFactory.seed = 0
    section("robots.txt and terms")
    robots_allows(f"{SITE}/plugin/woocommerce/reviews/page/2/")
    robots_allows(f"{SITE}/topic/example/")
    quote_terms("https://wordpress.org/about/privacy/", ["scrap", "crawl", "automated"], 3)
    quote_terms("https://wordpress.org/support/guidelines/", ["scrap", "crawl", "automated", "commercial"], 3)

    section("Plugins of known companies")
    total, reachable, stars_all, texts, sample = 0, 0, [0] * 5, [], None
    for slug in PLUGINS:
        time.sleep(1)
        first = get(f"{SITE}/plugin/{slug}/reviews/")
        if first.status_code != 200:
            continue
        bars = [int(n.replace(",", "")) for n in re.findall(r'ratings-bars__bar-count">([\d,]+)<', first.text)]
        rows = read_list(first.text)
        pages = max([int(n) for n in re.findall(r"/reviews/page/(\d+)/", first.text)] or [1])
        dates = []
        for url, title, stars in rows[:TEXTS_EACH]:
            time.sleep(1)
            text, date = read_review(get(url).text)
            texts.append(text)
            dates.append(date)
            if sample is None and text:
                sample = {"url": url, "title": title, "rating": stars, "date": date, "text": text}
        total += sum(bars)
        reachable += sum(min(n, 49 * 30) for n in bars)      # at most 49 pages of 30 per star level
        stars_all = [a + b for a, b in zip(stars_all, reversed(bars))]
        print(f"  {slug}: reviews={sum(bars)} stars_5_to_1={bars} on_page={len(rows)} pages={pages} dates_read={dates}")
    print(f"in total: plugins={len(PLUGINS)} reviews={total} listed_with_star_filter={reachable} stars_1_to_5={stars_all}")
    print(f"reviews opened: {len(texts)}; with text: {sum(map(bool, texts))}; in English: {sum(map(is_english, texts))}")

    section("Paging")
    time.sleep(PAUSE)
    a = {u for u, *_ in read_list(get(f"{SITE}/plugin/woocommerce/reviews/").text)}
    time.sleep(PAUSE)
    b = {u for u, *_ in read_list(get(f"{SITE}/plugin/woocommerce/reviews/page/2/").text)}
    time.sleep(PAUSE)
    low = read_list(get(f"{SITE}/plugin/woocommerce/reviews/?filter=1").text)
    print(f"page 1: {len(a)} reviews; page 2: {len(b)}; on both: {len(a & b)}; filter=1 gives stars {sorted({s for *_, s in low})}")
    if sample:
        dump("Sample review (no user fields)", sample, 900)


if __name__ == "__main__":
    main()
