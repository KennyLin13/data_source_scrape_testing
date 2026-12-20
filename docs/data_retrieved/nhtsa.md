# NHTSA vehicle complaints ➕ *new*
Probe: [`probes/nhtsa.py`](../../probes/nhtsa.py) · Raw output: [`results/nhtsa.txt`](../../results/nhtsa.txt)

## Verified
- US Dept. of Transportation; no key; data.gov lists `accessLevel public`
- 2022 Camry 72 · 2023 Model 3 445 · 2021 Escape 395 complaints; newest filed 12/17/2026
- **Daily refresh**: bulk `FLAT_CMPL.zip` (380 MB) `Last-Modified: Sat, 19 Dec 2026`
- Fields: free-text summary, components, crash / fire / injuries, incident and filing dates, partial VIN

## Caveats
- Model names must match NHTSA spelling ("model y", "f-150" → 0); look up via `/products/vehicle/models`
- Complaints only (negative by nature); vehicles only

**Use for: physical-product complaint text.**
