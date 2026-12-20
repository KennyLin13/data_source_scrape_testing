# probes/datasets.py
"""Historical datasets (development / experimentation, not live collection).
Each check reads a small slice of the real file (HTTP Range request) to confirm
the data exists and what fields it has, and quotes the licence text we found."""
import gzip, json, struct, time, zlib
from probes.common import get, section, quote_terms, PAUSE

NAME = "datasets"


def head_bytes(url, n=200_000):
    r = get(url, headers={"Range": f"bytes=0-{n - 1}"})
    total = r.headers.get("content-range", "").split("/")[-1] or r.headers.get("content-length")
    print("status:", r.status_code, "total_size_bytes:", total)
    return r.content


def first_jsonl(raw, gz=False):
    if gz:
        raw = zlib.decompressobj(16 + zlib.MAX_WBITS).decompress(raw)
    return json.loads(raw.split(b"\n")[0])


def first_zip_entry(raw):
    """Inflate the start of the first file inside a zip (no full download)."""
    sig, _, _, method, _, _, _, csize, _, nlen, xlen = struct.unpack("<IHHHHHIIIHH", raw[:30])
    name = raw[30:30 + nlen].decode()
    body = raw[30 + nlen + xlen:]
    text = zlib.decompressobj(-15).decompress(body) if method == 8 else body
    return name, text.decode("utf-8", "replace")


def amazon_2023():
    section("Amazon Reviews 2023 (McAuley Lab, Hugging Face)")
    d = get("https://huggingface.co/api/datasets/McAuley-Lab/Amazon-Reviews-2023").json()
    print("gated:", d.get("gated"), "licence_tags:", [t for t in d.get("tags", []) if t.startswith("license")] or "none")
    tree = get("https://huggingface.co/api/datasets/McAuley-Lab/Amazon-Reviews-2023/tree/main/raw/review_categories").json()
    print("category_files:", len(tree), "total_GB:", round(sum(f.get("size", 0) for f in tree) / 1e9, 1))
    rec = first_jsonl(head_bytes("https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/resolve/main/raw/review_categories/Appliances.jsonl", 20_000))
    print("fields:", list(rec)); print("sample:", {k: str(v)[:150] for k, v in rec.items() if k != "images"})
    quote_terms("https://huggingface.co/datasets/McAuley-Lab/Amazon-Reviews-2023/discussions/1", ["not in a position", "research purposes"], 2, 160)


def google_local():
    section("Google Local Reviews 2021 (McAuley Lab, UCSD)")
    quote_terms("https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/", ["licen", "academic", "non-commercial", "research"], 2, 120)
    rec = first_jsonl(head_bytes("https://mcauleylab.ucsd.edu/public_datasets/gdrive/googlelocal/review-Alaska.json.gz", 50_000), gz=True)
    print("fields:", list(rec)); print("sample:", {k: str(v)[:150] for k, v in rec.items() if k not in ("pics",)})


def yelp_open():
    section("Yelp Open Dataset")
    quote_terms("https://business.yelp.com/data/resources/open-dataset/", ["non-commercial", "academic", "personal", "educational"], 3, 120)
    d = get("https://huggingface.co/api/datasets/Yelp/yelp_review_full").json()
    print("HF mirror Yelp/yelp_review_full licence_tags:", [t for t in d.get("tags", []) if t.startswith("license")])
    print("Full dataset download sits behind a licence-acceptance form: not downloaded.")


def cfpb_archive():
    section("CFPB complaint narratives archive (2011 - 2026-08-14)")
    quote_terms("https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/",
                ["Archive of consumer complaints received"], 1, 120)
    name, text = first_zip_entry(head_bytes("https://files.consumerfinance.gov/f/documents/CCDB_Export_12_July_2025_through_August_2025.zip", 400_000))
    import csv, io
    rows = list(csv.DictReader(io.StringIO(text.rsplit("\n", 1)[0])))[:-1]  # drop cut-off last row
    with_text = [r for r in rows if r.get("Consumer complaint narrative", "").strip()]
    print("first_file_in_zip:", name, "| columns:", list(rows[0].keys()) if rows else None)
    print(f"rows_in_first_400KB={len(rows)} with_narrative={len(with_text)}")
    if with_text:
        r = with_text[0]
        print("sample:", r["Date received"], r["Company"], "|", r["Product"], "|", r["Consumer complaint narrative"][:400])


def main():
    for fn in (amazon_2023, google_local, yelp_open, cfpb_archive):
        try:
            fn()
        except Exception as e:
            print(f"{fn.__name__} FAILED: {type(e).__name__}: {e}")
        time.sleep(PAUSE)


if __name__ == "__main__":
    main()
