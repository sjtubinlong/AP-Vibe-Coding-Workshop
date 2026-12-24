"""Tests for the demo module."""

import io
import unittest
from contextlib import redirect_stdout
from datetime import date
from unittest import mock

import demo


class GreetTest(unittest.TestCase):
    """Tests the date greeting."""

    def test_prints_today_in_iso_format(self):
        """Print the date returned by the local clock."""
        output = io.StringIO()
        with mock.patch("demo.date") as mock_date, redirect_stdout(output):
            mock_date.today.return_value = date(2026, 12, 24)
            demo.greet()

        self.assertEqual(output.getvalue(), "2026-12-24\n")


if __name__ == "__main__":
    unittest.main()
