"""python -m data_cleaning load | report | export     (run from the repo root)"""
import argparse
import sys
from pathlib import Path

from data_cleaning import pipeline, report
from data_cleaning.export import export
from database import db as database

ROOT = Path(__file__).parent.parent
OUTPUT = Path(__file__).parent / "data"


def main():
    parser = argparse.ArgumentParser(prog="data_cleaning")
    parser.add_argument("command", choices=["load", "report", "export"])
    parser.add_argument("--raw", default=ROOT / "data_ingestion/data/raw", help="folder with collected reviews")
    parser.add_argument("--db", default=database.DEFAULT_PATH, help="database file")
    args = parser.parse_args()

    if args.command == "load":
        summary = pipeline.run(args.raw, ROOT / "data_ingestion/config/ingestion.toml", args.db, OUTPUT / "rejected.csv")
        for name, value in summary.items():
            print(f"{name}: {value}")
        return 0
    if not Path(args.db).exists():
        print("No database yet. Run: python -m data_cleaning load")
        return 1
    db = database.connect(args.db)
    if args.command == "report":
        return 0 if report.print_report(db) else 1
    for file, counts in export(db, OUTPUT / "training.jsonl", OUTPUT / "training_unbalanced.jsonl").items():
        print(f"{file}: {sum(counts.values())} reviews")
        for (split, name), count in sorted(counts.items()):
            print(f"  {split:<11} {name:<9} {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
