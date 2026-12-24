"""Read an Iowa BigQuery sample via gcloud ADC. No SQL jobs or cloud writes."""

import argparse
import csv
import os
import re
import sys
import tempfile
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from google.cloud import bigquery

TABLE = "bigquery-public-data.iowa_liquor_sales.sales"
REQUIRED = {
    "date",
    "category_name",
    "sale_dollars",
    "state_bottle_cost",
    "bottles_sold",
}


def fetch(client):
    """Fetch and aggregate a sample from the public table.

    Args:
        client: BigQuery client used to read the table.

    Returns:
        Sorted rows containing date, category, sales, and cost.
    """
    table = client.get_table(TABLE, timeout=20)
    columns = [f for f in table.schema if f.name in REQUIRED]
    size = table.num_rows
    if len(columns) != len(REQUIRED) or not size or size < 5000:
        raise ValueError("Check the table schema and row count.")
    print("Connected to", TABLE, "| Location", table.location, flush=True)
    totals = defaultdict(lambda: [Decimal(0), Decimal(0)])
    seen = kept = 0
    for block in range(10):
        start = size * (2 * block + 1) // 20
        rows = client.list_rows(
            table,
            selected_fields=columns,
            start_index=start,
            max_results=500,
            page_size=500,
            timeout=20,
        )
        for r in rows:
            seen += 1
            cat = (r.category_name or "").strip().upper()
            if not (
                cat
                and r.date
                and r.bottles_sold
                and r.bottles_sold > 0
                and r.sale_dollars
                and r.sale_dollars > 0
                and r.state_bottle_cost is not None
                and r.state_bottle_cost >= 0
            ):
                continue
            if cat[0] in "=+-@":
                raise ValueError("Unexpected category. Review the source.")
            amounts = totals[r.date.isoformat(), cat]
            amounts[0] += Decimal(str(r.sale_dollars)).quantize(
                Decimal(".01"), rounding=ROUND_HALF_UP
            )
            amounts[1] += (
                Decimal(str(r.state_bottle_cost)) * r.bottles_sold
            ).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
            kept += 1
    if seen != 5000 or not totals:
        raise ValueError("Incomplete preview. Existing file unchanged.")
    print("Preview rows:", seen, "| Valid:", kept, "| Grouped:", len(totals))
    return [
        (day, cat, format(s, ".2f"), format(c, ".2f"))
        for (day, cat), (s, c) in sorted(totals.items())
    ]


def save(rows):
    """Save the aggregated sample as a CSV.

    Args:
        rows: Nonempty aggregated sample rows.
    """
    folder = Path(__file__).resolve().parent / "data"
    folder.mkdir(exist_ok=True)
    dest = folder / "iowa_live.csv"
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8-sig", newline="", dir=folder, delete=False
    ) as f:
        temp = Path(f.name)
        w = csv.writer(f)
        w.writerow(["date", "category", "sales", "cost"])
        w.writerows(rows)
    try:
        os.replace(temp, dest)
    finally:
        if temp.exists():
            temp.unlink()
    print("Saved data/iowa_live.csv |", rows[0][0], "to", rows[-1][0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--project", required=True, help="Your approved Google Cloud project ID"
    )
    args = parser.parse_args()
    if (
        not re.fullmatch(r"[a-z][a-z0-9-]{4,28}[a-z0-9]", args.project)
        or args.project == "bigquery-public-data"
    ):
        parser.error("Enter your own approved Project ID.")
    try:
        with bigquery.Client(project=args.project, location="US") as client:
            save(fetch(client))
    except Exception as exc:
        print("Refresh failed:", type(exc).__name__, file=sys.stderr)
        print(
            "Check gcloud ADC, Project ID, access to the public table and "
            "network. Do not share credentials.",
            file=sys.stderr,
        )
        sys.exit(1)
