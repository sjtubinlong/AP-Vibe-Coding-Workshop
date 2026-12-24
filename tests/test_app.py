"""Tests for filtering the fixed sales sample."""

import csv
import io
import unittest
from decimal import Decimal
from pathlib import Path

from app import select_rows
from core import load_rows, summarize
from export import export_csv


class SelectRowsTests(unittest.TestCase):
    """Verify dashboard filters and the resulting summaries."""

    def setUp(self):
        """Load the fixed sample for each test."""
        sample = Path(__file__).resolve().parents[1] / "data" / "iowa_sales.csv"
        self.rows = load_rows(sample)

    def test_default_year(self):
        """Select all records in the default 2025 date range."""
        selected = select_rows(self.rows, "2025-01-01", "2025-12-31", "")

        self.assertEqual(len(selected), 282)

    def test_april_summary_and_csv(self):
        """Match the April summary and exported monthly sales."""
        selected = select_rows(self.rows, "2025-04-01", "2025-04-30", "")
        summary = summarize(selected)
        exported = list(csv.DictReader(io.StringIO(export_csv(selected))))

        self.assertEqual(summary["count"], 34)
        self.assertEqual(summary["sales"], Decimal("6108.99"))
        self.assertEqual(len(exported), 1)
        self.assertEqual(exported[0]["month"], "2025-04")
        self.assertEqual(exported[0]["sales"], "6108.99")

    def test_spiced_rum_all_dates(self):
        """Select SPICED RUM across all dates."""
        selected = select_rows(self.rows, "", "", "SPICED RUM")
        summary = summarize(selected)

        self.assertEqual(round(summary["margin"], 6), Decimal("0.333136"))

    def test_no_matching_records(self):
        """Leave margin unavailable when no records match."""
        selected = select_rows(self.rows, "1800-01-01", "1800-12-31", "")

        self.assertEqual(selected, [])
        self.assertIsNone(summarize(selected)["margin"])


if __name__ == "__main__":
    unittest.main()
