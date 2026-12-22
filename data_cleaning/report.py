"""Prints the health checks and an overview of what is in the database."""
import re
from pathlib import Path

CHECKS = Path(__file__).parent / "checks.sql"

OVERVIEW = {
    "Reviews per source": """
        SELECT s.name AS source, COUNT(*) AS reviews, COUNT(DISTINCT b.business_id) AS businesses,
               ROUND(AVG(LENGTH(body))) AS avg_length, MIN(DATE(reviewed_at)) AS oldest, MAX(DATE(reviewed_at)) AS newest
        FROM reviews JOIN businesses b USING (business_id) JOIN sources s USING (source_id)
        GROUP BY s.name ORDER BY reviews DESC""",
    "Reviews per star rating": """
        SELECT rating, COUNT(*) AS reviews, SUM(review_type = 'product') AS product, SUM(review_type = 'service') AS service
        FROM reviews GROUP BY rating""",
    "Reviews per category": """
        SELECT category, COUNT(*) AS reviews, COUNT(DISTINCT business_id) AS businesses,
               SUM(rating <= 2) AS negative, SUM(rating = 3) AS neutral, SUM(rating >= 4) AS positive
        FROM reviews JOIN businesses USING (business_id) GROUP BY category ORDER BY reviews DESC""",
    "Collection runs with an error": """
        SELECT run_id, name AS business, view, SUBSTR(error, 1, 80) AS error
        FROM collection_runs JOIN businesses USING (business_id) WHERE error IS NOT NULL""",
}


def run_checks(db) -> dict[str, int]:
    """{check name: number of bad rows}"""
    parts = re.split(r"^-- name: (.+)$", CHECKS.read_text(encoding="utf-8"), flags=re.M)[1:]
    return {name.strip(): db.execute(query).fetchone()[0] for name, query in zip(parts[::2], parts[1::2])}


def print_table(rows):
    if not rows:
        return print("  none")
    table = [rows[0].keys()] + [["" if v is None else str(v) for v in row] for row in rows]
    widths = [max(len(row[i]) for row in table) for i in range(len(table[0]))]
    for row in table:
        print("  " + "  ".join(value.ljust(width) for value, width in zip(row, widths)))


def print_report(db) -> bool:
    print("Health checks")
    results = run_checks(db)
    for name, bad in results.items():
        print(f"  {'PASS' if bad == 0 else 'FAIL'}  {name}" + (f": {bad}" if bad else ""))
    for title, query in OVERVIEW.items():
        print(f"\n{title}")
        print_table(db.execute(query).fetchall())
    return not any(results.values())
