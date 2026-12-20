# Apple App Store: not recommended (legal)
Probe: [`probes/apple_appstore.py`](../../probes/apple_appstore.py) · Raw output: [`results/apple_appstore.txt`](../../results/apple_appstore.txt)

## What works technically (verified)
- Public RSS feed; `robots.txt` allows it
- Cap: pages 1–10 × 50; page 11 → HTTP 400. For WhatsApp that is only **~7 days** of reviews
- us / gb / de / jp return different reviews (0 overlap)
- Intermittent: `page=1` once returned 0 while pages 2–10 returned 50; `sources/appstore.py` stops at the first empty page

## Why it is off the list (verified, Apple Media Services Terms)
- "You may not use any software, device, automated process … to scrape, copy, or perform measurement, analysis, or monitoring of, any portion of the Content or Services."
- "you may not use the Services, Content, or any outputs … to train, fine-tune, or improve any artificial intelligence model"
- → automated collection **and** model training are both prohibited

## Legitimate alternative
- **App Store Connect API** returns customer reviews for apps **you own**. A client with an app can grant access to its own reviews
