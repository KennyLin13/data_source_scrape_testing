# probes/global_journeys.py
"""Global Journeys: a travel agency that publishes its customers' reviews of
tour operators and cruise lines. Read from the public web pages; no key."""
import re
import time
from probes.common import PAUSE, get, section, dump, robots_allows, quote_terms
from probes.wordpress_org import plain

NAME = "global_journeys"
SITE = "https://www.globaljourneys.com"
OPERATORS = ["trafalgar", "apt", "intrepid", "gadventures", "viking", "royal-caribbean", "celebrity-cruises", "princess", "ncl"]


def read_reviews(page):
    """Each review on a page, without the reviewer's name."""
    rows = []
    for card in re.findall(r"<article[^>]*listing-result-item.*?</article>", page, re.S):
        find = lambda pattern: (re.search(pattern, card, re.S) or [None, ""])[1]
        rows.append({"id": find(r'data-ref="(\d+)"'), "rating": find(r'itemprop="ratingValue"(?: content="|>)(\d)') or find(r"<span>(\d)\s*</span>/5"),
                     "title": plain(find(r'itemprop="name">(.*?)</span>&rdquo;')), "date": find(r'itemprop="datePublished" content="([\d-]+)'),
                     "trip": plain(find(r'<a href="/(?:trip|cruise|ship)[^>]*>(.*?)</a>')),
                     "text": plain(re.sub(r"<a [^>]*js-more-desc.*?</a>", "", find(r'<div class="(?:fs-14 )?mb-4"[^>]*>(.*?)</div>'), flags=re.S))})
    return rows


def main():
    section("robots.txt and terms")
    robots_allows(f"{SITE}/reviews")
    quote_terms(f"{SITE}/terms", ["scrap", "robot", "automated", "data mining", "commercial use", "reproduc", "copyright"], 4)
    time.sleep(PAUSE)

    section("Newest reviews of each operator")
    ids, sample, read = {}, None, []
    for name in ["", *OPERATORS]:
        time.sleep(PAUSE)
        html = get(f"{SITE}/reviews" + (f"/{name}" if name else "")).text
        rows = read_reviews(html)
        read += rows
        ids[name] = {r["id"] for r in rows}
        total = re.search(r"([\d,]+)\)? reviews", plain(html))
        print(f"  {name or 'all operators'}: reviews={total and total[1]} read={len(rows)} with_text={sum(bool(r['text']) for r in rows)} "
              f"with_rating={sum(bool(r['rating']) for r in rows)} newest={max((r['date'] for r in rows), default=None)}")
        sample = sample or next((r for r in rows if r["text"]), None)
    words = sorted(len(r["text"].split()) for r in read)
    print(f"median length: {words[len(words) // 2] if words else 0} words")

    section("Paging: Trafalgar page 1 vs page 2")
    time.sleep(PAUSE)
    second = {r["id"] for r in read_reviews(get(f"{SITE}/reviews/trafalgar?Page=2").text)}
    print(f"page 1: {len(ids['trafalgar'])}; page 2: {len(second)}; on both: {len(second & ids['trafalgar'])}")
    if sample:
        dump("Sample review (no reviewer name)", sample, 1200)


if __name__ == "__main__":
    main()
