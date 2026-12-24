"""Serve local sales summaries and CSV exports."""

import argparse
import csv
import io
import json
from datetime import date
from decimal import Decimal
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import core
import export

ROOT = Path(__file__).resolve().parent


def select_rows(rows, start, end, category):
    """Select rows using inclusive dates and an exact category match."""
    for value in (start, end):
        if value:
            try:
                parsed = date.fromisoformat(value)
                if parsed.isoformat() != value:
                    raise ValueError
            except ValueError as exc:
                raise ValueError("Dates must use YYYY-MM-DD format.") from exc
    if start and end and start > end:
        raise ValueError("Start date must not be after end date.")

    return [
        row
        for row in rows
        if (not start or row["date"] >= start)
        and (not end or row["date"] <= end)
        and (not category or row["category"] == category)
    ]


def _json_decimal(value):
    if isinstance(value, Decimal):
        return str(value)
    raise TypeError(f"Cannot serialize {type(value).__name__}.")


class DashboardServer(HTTPServer):
    """HTTP server holding a single loaded data snapshot."""

    def __init__(self, address, rows):
        """Bind the server and retain the loaded data."""
        self.rows = rows
        super().__init__(address, DashboardHandler)


class DashboardHandler(BaseHTTPRequestHandler):
    """Serve the dashboard page, summary, and CSV."""

    def _send(self, status, content_type, body, filename=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        if filename:
            self.send_header(
                "Content-Disposition", f'attachment; filename="{filename}"'
            )
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        """Handle requests for the local dashboard."""
        request = urlsplit(self.path)
        if request.path == "/":
            try:
                page = (ROOT / "index.html").read_bytes()
            except FileNotFoundError:
                self.send_error(404, "Dashboard page not found.")
                return
            except OSError as exc:
                self.log_error("Cannot read dashboard page: %s", exc)
                self.send_error(500, "Cannot read dashboard page.")
                return
            self._send(200, "text/html; charset=utf-8", page)
            return

        if request.path not in ("/api", "/csv"):
            self.send_error(404)
            return

        query = parse_qs(request.query, keep_blank_values=True)
        if any(
            len(query.get(key, [])) > 1 for key in ("start", "end", "category")
        ):
            self.send_error(400, "Filter parameters must not be repeated.")
            return
        try:
            selected = select_rows(
                self.server.rows,
                query.get("start", [""])[0],
                query.get("end", [""])[0],
                query.get("category", [""])[0],
            )
        except ValueError as exc:
            self.send_error(400, str(exc))
            return

        csv_text = export.export_csv(selected)
        if request.path == "/csv":
            self._send(
                200,
                "text/csv; charset=utf-8",
                csv_text.encode("utf-8"),
                "sales-summary.csv",
            )
            return

        monthly = [
            {"month": row["month"], "sales": row["sales"]}
            for row in csv.DictReader(io.StringIO(csv_text))
        ]
        result = {
            "summary": core.summarize(selected),
            "categories": sorted({row["category"] for row in self.server.rows}),
            "monthly": monthly,
        }
        body = json.dumps(result, default=_json_decimal).encode("utf-8")
        self._send(200, "application/json; charset=utf-8", body)


def main():
    """Start the dashboard server on the loopback interface."""
    parser = argparse.ArgumentParser(description="Serve the sales dashboard.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument(
        "--data", type=Path, default=ROOT / "data" / "iowa_sales.csv"
    )
    args = parser.parse_args()
    if not 0 <= args.port <= 65535:
        parser.error("Port must be between 0 and 65535.")
    try:
        rows = core.load_rows(args.data)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Cannot load data: {exc}\n")

    with DashboardServer(("127.0.0.1", args.port), rows) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
