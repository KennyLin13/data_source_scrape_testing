"""Command line:  python -m ingestion list | run [--config FILE] [--output DIR]"""
import argparse
import logging
import sys

from ingestion import registry
from ingestion.config import load_config
from ingestion.pipeline import run_jobs
from ingestion.storage import JsonlStore


def main():
    parser = argparse.ArgumentParser(prog="python -m ingestion")
    parser.add_argument("command", choices=["list", "run"])
    parser.add_argument("--config", default="config/ingestion.toml")
    parser.add_argument("--output", default="data/raw")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    registry.discover()
    if args.command == "list":
        print("\n".join(registry.available()) or "no sources plugged in yet")
        return 0

    jobs = load_config(args.config)
    if not any(job.enabled for job in jobs):
        print(f"no enabled jobs in {args.config}")
        return 0
    results = run_jobs(jobs, JsonlStore(args.output))
    for r in results:
        print(f"{r.source}/{r.target}: {r.new_records} new in {r.pages} page(s) - "
              f"{'FAILED ' + r.error if r.error else r.stopped_because}")
    return 1 if any(r.error for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
