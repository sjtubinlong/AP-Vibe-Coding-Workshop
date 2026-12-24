"""Tests for loading and summarizing sales records."""

import importlib
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path


class SummarizeTests(unittest.TestCase):
    """Verify sales summaries and input validation."""

    def setUp(self):
        """Load the core module for each test."""
        self.core = importlib.import_module("core")

    def test_summarize_uses_total_sales_and_cost(self):
        """Calculate margin from total sales and cost."""
        rows = [
            {
                "date": "2025-01-01",
                "category": "A",
                "sales": Decimal("162"),
                "cost": Decimal("108"),
            },
            {
                "date": "2025-01-02",
                "category": "B",
                "sales": Decimal("7.20"),
                "cost": Decimal("9.60"),
            },
        ]

        result = self.core.summarize(rows)

        self.assertEqual(result["count"], 2)
        self.assertEqual(result["sales"], Decimal("169.20"))
        self.assertEqual(result["cost"], Decimal("117.60"))
        self.assertEqual(result["profit"], Decimal("51.60"))
        self.assertEqual(round(result["margin"], 6), Decimal("0.304965"))

    def test_empty_rows_have_no_margin(self):
        """Leave margin unavailable when there are no rows."""
        result = self.core.summarize([])

        self.assertIsNone(result["margin"])

    def test_2025_sample_summary(self):
        """Verify the fixed sample's 2025 totals."""
        sample = Path(__file__).resolve().parents[1] / "data" / "iowa_sales.csv"
        rows = self.core.load_rows(sample)
        result = self.core.summarize(
            [row for row in rows if "2025-01-01" <= row["date"] <= "2025-12-31"]
        )

        self.assertEqual(result["count"], 282)
        self.assertEqual(result["sales"], Decimal("42770.43"))
        self.assertEqual(result["profit"], Decimal("14253.70"))

    def test_spiced_rum_summary_for_all_dates(self):
        """Verify the all-dates SPICED RUM summary."""
        sample = Path(__file__).resolve().parents[1] / "data" / "iowa_sales.csv"
        rows = self.core.load_rows(sample)
        result = self.core.summarize(
            [row for row in rows if row["category"] == "SPICED RUM"]
        )

        self.assertEqual(result["count"], 145)
        self.assertEqual(round(result["margin"], 6), Decimal("0.333136"))

    def test_invalid_amount_reports_line_number(self):
        """Report the line number of an invalid amount."""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"
            path.write_text(
                "date,category,sales,cost\n"
                "2025-01-01,A,1.00,0.50\n"
                "2025-01-02,B,invalid,1.00\n",
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, r"Line 3:.*sales"):
                self.core.load_rows(path)


if __name__ == "__main__":
    unittest.main()
