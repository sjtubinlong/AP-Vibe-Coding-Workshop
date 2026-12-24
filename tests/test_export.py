"""Tests for the summary CSV export."""

import csv
import importlib
import io
import unittest
from decimal import Decimal
from pathlib import Path

import core


class ExportCsvTests(unittest.TestCase):
    """Verify exported summary columns and values."""

    def setUp(self):
        """Load the export interface for each test."""
        self.export = importlib.import_module("export")

    def test_spiced_rum_monthly_summaries(self):
        """Export all-dates SPICED RUM totals by month."""
        sample = Path(__file__).resolve().parents[1] / "data" / "iowa_sales.csv"
        rows = [
            row
            for row in core.load_rows(sample)
            if row["category"] == "SPICED RUM"
        ]

        reader = csv.DictReader(io.StringIO(self.export.export_csv(rows)))
        self.assertEqual(
            reader.fieldnames,
            ["month", "count", "sales", "cost", "profit", "margin"],
        )
        result = list(reader)
        self.assertGreater(len(result), 1)
        self.assertEqual(
            [row["month"] for row in result],
            sorted({row["date"][:7] for row in rows}),
        )
        self.assertEqual(sum(int(row["count"]) for row in result), 145)
        self.assertEqual(
            sum(Decimal(row["sales"]) for row in result), Decimal("15220.57")
        )

    def test_monthly_values_and_zero_sales(self):
        """Group dates by month and leave a zero-sales margin blank."""
        rows = [
            {"date": "2025-02-01", "sales": Decimal("0"), "cost": Decimal("2")},
            {
                "date": "2025-01-02",
                "sales": Decimal("7.20"),
                "cost": Decimal("9.60"),
            },
            {
                "date": "2025-01-01",
                "sales": Decimal("162"),
                "cost": Decimal("108"),
            },
        ]

        result = list(csv.DictReader(io.StringIO(self.export.export_csv(rows))))

        self.assertEqual(
            result,
            [
                {
                    "month": "2025-01",
                    "count": "2",
                    "sales": "169.20",
                    "cost": "117.60",
                    "profit": "51.60",
                    "margin": "0.304965",
                },
                {
                    "month": "2025-02",
                    "count": "1",
                    "sales": "0.00",
                    "cost": "2.00",
                    "profit": "-2.00",
                    "margin": "",
                },
            ],
        )

    def test_empty_summary_has_only_header(self):
        """Export no monthly rows when no records match."""
        reader = csv.DictReader(io.StringIO(self.export.export_csv([])))
        self.assertEqual(
            reader.fieldnames,
            ["month", "count", "sales", "cost", "profit", "margin"],
        )
        self.assertEqual(list(reader), [])


if __name__ == "__main__":
    unittest.main()
