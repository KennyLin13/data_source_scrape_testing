# probes/run_all.py
"""Run every probe and save each one's output to results/<source>.txt.
Usage (from repo root):  python -m probes.run_all [source ...]"""
import contextlib, datetime, io, sys, time
from pathlib import Path

from probes import apple_appstore, google_play, steam, cfpb, bestbuy, restricted_sites
from probes.common import run, PAUSE

RESULTS = Path(__file__).resolve().parent.parent / "results"

PROBES = {m.NAME: m.main for m in (apple_appstore, google_play, steam, cfpb, bestbuy)}
PROBES.update(restricted_sites.PROBES)


def main(selected):
    RESULTS.mkdir(exist_ok=True)
    for name, fn in PROBES.items():
        if selected and name not in selected:
            continue
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print(f"# probe: {name}  run_at: {datetime.datetime.now().astimezone().isoformat(timespec='seconds')}")
            run(name, fn)
        (RESULTS / f"{name}.txt").write_text(buf.getvalue(), encoding="utf-8")
        print(f"{name}: wrote results/{name}.txt ({len(buf.getvalue())} chars)")
        time.sleep(PAUSE)


if __name__ == "__main__":
    main(set(sys.argv[1:]))
