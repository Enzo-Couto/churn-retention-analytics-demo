"""Summarize customer retention from a synthetic CSV dataset."""
from __future__ import annotations

import argparse
import csv
import re
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

REQUIRED_FIELDS = {"customer_id", "plan", "status", "monthly_fee", "signup_month"}
SIGNUP_MONTH_PATTERN = re.compile(r"\d{4}-(0[1-9]|1[0-2])")


def read_subscriptions(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED_FIELDS - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
        return list(reader)


def summarize(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    groups: dict[str, list[tuple[str, Decimal]]] = defaultdict(list)
    seen_ids: set[str] = set()
    for row in rows:
        # Short CSV rows leave missing cells as None, so read every field defensively.
        customer_id = (row.get("customer_id") or "").strip()
        if not customer_id:
            raise ValueError("customer_id cannot be empty")
        if customer_id in seen_ids:
            raise ValueError(f"Duplicate customer_id: {customer_id}")
        seen_ids.add(customer_id)

        plan = (row.get("plan") or "").strip()
        if not plan:
            raise ValueError(f"plan cannot be empty for {customer_id}")
        signup_month = (row.get("signup_month") or "").strip()
        if not SIGNUP_MONTH_PATTERN.fullmatch(signup_month):
            raise ValueError(f"signup_month must use YYYY-MM for {customer_id}: {signup_month!r}")
        status = (row.get("status") or "").strip().lower()
        if status not in {"active", "churned"}:
            raise ValueError(f"Unsupported status for {customer_id}: {status}")
        try:
            fee = Decimal((row.get("monthly_fee") or "").strip())
        except InvalidOperation as exc:
            raise ValueError(f"Invalid monthly_fee for {customer_id}") from exc
        if not fee.is_finite() or fee < 0:
            raise ValueError(f"monthly_fee must be a non-negative number for {customer_id}")
        groups[plan].append((status, fee))

    result = []
    for plan, customers in sorted(groups.items()):
        total = len(customers)
        churned = sum(status == "churned" for status, _ in customers)
        avg_fee = sum((fee for _, fee in customers), Decimal("0")) / total
        result.append({
            "plan": plan,
            "customers": str(total),
            "churned": str(churned),
            "churn_rate": f"{churned / total:.1%}",
            "average_monthly_fee": f"{avg_fee:.2f}",
        })
    return result


def write_report(rows: list[dict[str, str]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    fields = ("plan", "customers", "churned", "churn_rate", "average_monthly_fee")
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a churn summary grouped by plan.")
    parser.add_argument("--input", type=Path, default=Path("data/subscriptions.csv"))
    parser.add_argument("--output", type=Path, default=Path("output/retention_by_plan.csv"))
    args = parser.parse_args()

    report = summarize(read_subscriptions(args.input))
    write_report(report, args.output)
    print(f"Wrote {len(report)} plan summaries to {args.output}")


if __name__ == "__main__":
    main()
