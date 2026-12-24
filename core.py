"""Core calculations for the sales dashboard."""

import csv
from datetime import date
from decimal import Decimal, InvalidOperation


def load_rows(path):
    """Load and validate sales records from a UTF-8 CSV file."""
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        try:
            fieldnames = reader.fieldnames
            required = {"date", "category", "sales", "cost"}
            if not fieldnames or len(fieldnames) != len(set(fieldnames)):
                raise ValueError("Line 1: missing or duplicate column names")
            missing = required - set(fieldnames)
            if missing:
                columns = ", ".join(sorted(missing))
                raise ValueError(
                    f"Line 1: missing required columns: {columns}"
                )

            for row in reader:
                line = reader.line_num
                if None in row or any(value is None for value in row.values()):
                    raise ValueError(f"Line {line}: incorrect number of fields")

                try:
                    parsed_date = date.fromisoformat(row["date"])
                    if parsed_date.isoformat() != row["date"]:
                        raise ValueError("date must use YYYY-MM-DD format")
                except ValueError as exc:
                    raise ValueError(
                        f"Line {line}: invalid date: {row['date']!r}"
                    ) from exc

                if not row["category"].strip():
                    raise ValueError(f"Line {line}: category must not be empty")

                for field in ("sales", "cost"):
                    try:
                        amount = Decimal(row[field])
                    except InvalidOperation as exc:
                        raise ValueError(
                            f"Line {line}: invalid {field}: {row[field]!r}"
                        ) from exc
                    if not amount.is_finite():
                        raise ValueError(f"Line {line}: {field} must be finite")
                    row[field] = amount

                rows.append(row)
        except csv.Error as exc:
            raise ValueError(
                f"Line {reader.reader.line_num}: invalid CSV: {exc}"
            ) from exc
    return rows


def summarize(rows):
    """Summarize sales, cost, profit, and gross margin for the given rows."""
    sales = sum((row["sales"] for row in rows), Decimal("0"))
    cost = sum((row["cost"] for row in rows), Decimal("0"))
    profit = sales - cost
    margin = profit / sales if sales else None
    return {
        "count": len(rows),
        "sales": sales,
        "cost": cost,
        "profit": profit,
        "margin": margin,
    }
