# Churn Retention Analytics Demo

A dependency-free Python command-line example that summarizes subscription retention by plan using a small synthetic dataset.

> **Portfolio demo:** all rows are fictional and generated for this example. The project is not connected to any customer system and does not contain company data.

## What it demonstrates

- Input schema validation and clear errors for invalid, incomplete or duplicate records
- Churn-rate and average monthly-fee aggregation by plan
- Decimal-safe handling of monetary values
- CSV report generation from a reproducible CLI

## Requirements

- Python 3.10 or newer
- No third-party packages

## Run

```bash
python analyze_retention.py
```

To use another input and output path:

```bash
python analyze_retention.py --input data/subscriptions.csv --output output/retention_by_plan.csv
```

The report includes each plan's customer count, churned count, churn rate, and average monthly fee.

Example report:

```csv
plan,customers,churned,churn_rate,average_monthly_fee
Basic,3,1,33.3%,29.90
Plus,3,1,33.3%,59.90
Premium,2,0,0.0%,99.90
```

## Tests

```bash
python -m unittest
```

GitHub Actions runs the tests and builds the sample report on Python 3.10 and 3.13 for every push and pull request.

## Project structure

```text
.
├── analyze_retention.py
├── data/
│   └── subscriptions.csv
├── tests/
│   └── test_analyze_retention.py
└── output/                 # generated locally
```

This is a compact example for learning and portfolio review. Real retention analysis requires a clearly defined observation window, cancellation rules, and privacy controls.

## License

MIT
