"""Tests for the retention summary. Run with: python -m unittest"""
from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

import analyze_retention as retention

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "subscriptions.csv"


def make_row(customer_id: str = "c-1", **overrides: str) -> dict[str, str]:
    row = {
        "customer_id": customer_id,
        "plan": "Basic",
        "status": "active",
        "monthly_fee": "29.90",
        "signup_month": "2025-08",
    }
    row.update(overrides)
    return row


class SummarizeTests(unittest.TestCase):
    def test_sample_report_matches_readme(self) -> None:
        report = retention.summarize(retention.read_subscriptions(SAMPLE))
        self.assertEqual(
            [(r["plan"], r["customers"], r["churned"], r["churn_rate"], r["average_monthly_fee"]) for r in report],
            [
                ("Basic", "3", "1", "33.3%", "29.90"),
                ("Plus", "3", "1", "33.3%", "59.90"),
                ("Premium", "2", "0", "0.0%", "99.90"),
            ],
        )

    def test_normalizes_status_and_plan_whitespace(self) -> None:
        report = retention.summarize([
            make_row("c-1", status=" CHURNED ", plan=" Basic "),
            make_row("c-2", monthly_fee="30.10"),
        ])
        self.assertEqual(len(report), 1)
        self.assertEqual(report[0]["churned"], "1")
        self.assertEqual(report[0]["churn_rate"], "50.0%")
        self.assertEqual(report[0]["average_monthly_fee"], "30.00")

    def test_rejects_badly_formatted_signup_months(self) -> None:
        for value in ["", "08/2025", "2025-8", "2025-00"]:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "signup_month"):
                retention.summarize([make_row(signup_month=value)])

    def test_empty_input_returns_empty_report(self) -> None:
        self.assertEqual(retention.summarize([]), [])

    def test_invalid_rows_raise_clear_errors(self) -> None:
        cases = {
            "Duplicate customer_id": [make_row("c-1"), make_row("c-1")],
            "customer_id cannot be empty": [make_row(" ")],
            "plan cannot be empty": [make_row(plan="")],
            "signup_month must use YYYY-MM": [make_row(signup_month="2025-13")],
            "Unsupported status": [make_row(status="paused")],
            "Invalid monthly_fee": [make_row(monthly_fee="abc")],
            "non-negative": [make_row(monthly_fee="-1")],
        }
        for message, rows in cases.items():
            with self.subTest(message=message), self.assertRaisesRegex(ValueError, message):
                retention.summarize(rows)

    def test_short_csv_row_raises_value_error(self) -> None:
        row = make_row()
        row["status"] = None  # what csv.DictReader yields for a missing cell
        with self.assertRaises(ValueError):
            retention.summarize([row])


class FileTests(unittest.TestCase):
    def test_missing_columns_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "bad.csv"
            source.write_text("customer_id,plan\nc-1,Basic\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing required columns"):
                retention.read_subscriptions(source)

    def test_write_report_creates_parent_folder(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "nested" / "report.csv"
            retention.write_report(retention.summarize([make_row()]), output)
            with output.open(encoding="utf-8") as handle:
                self.assertEqual(next(csv.DictReader(handle))["plan"], "Basic")


if __name__ == "__main__":
    unittest.main()
