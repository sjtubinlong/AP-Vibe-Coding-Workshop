"""Export sales summaries as CSV."""

import csv
import io
from collections import defaultdict

import core


def export_csv(rows):
    """Return a CSV with one summary per month for the provided rows."""
    monthly_rows = defaultdict(list)
    for row in rows:
        monthly_rows[row["date"][:7]].append(row)

    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["month", "count", "sales", "cost", "profit", "margin"])
    for month in sorted(monthly_rows):
        summary = core.summarize(monthly_rows[month])
        writer.writerow(
            [
                month,
                summary["count"],
                f'{summary["sales"]:.2f}',
                f'{summary["cost"]:.2f}',
                f'{summary["profit"]:.2f}',
                (
                    f'{summary["margin"]:.6f}'
                    if summary["margin"] is not None
                    else ""
                ),
            ]
        )
    return output.getvalue()
