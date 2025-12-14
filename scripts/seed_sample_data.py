"""
Creates a small sample dataset (CSV + XLSX) for quick local testing.

Run:
  python scripts/seed_sample_data.py
"""

from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


def main() -> None:
    data_dir = Path(_env("DATA_DIR", "./data"))
    samples_dir = data_dir / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)

    # Create a compact "enterprise-like" dataset
    start = date(2024, 1, 1)
    days = 90
    dates = [start + timedelta(days=i) for i in range(days)]

    df = pd.DataFrame(
        {
            "date": dates,
            "region": (["NA", "EU", "APAC"] * (days // 3)) + (["NA"] * (days % 3)),
            "channel": (["web", "mobile", "partner"] * (days // 3))
            + (["web"] * (days % 3)),
            "revenue": [float(1000 + (i % 17) * 73) for i in range(days)],
            "orders": [int(50 + (i % 11) * 3) for i in range(days)],
            "customer_id": [f"CUST-{10000 + i}" for i in range(days)],
            "is_promo": [(i % 10 == 0) for i in range(days)],
        }
    )

    csv_path = samples_dir / "sales_sample.csv"
    xlsx_path = samples_dir / "sales_sample.xlsx"

    df.to_csv(csv_path, index=False)
    df.to_excel(xlsx_path, index=False)

    print("Seeded sample files:")
    print(f" - {csv_path}")
    print(f" - {xlsx_path}")


if __name__ == "__main__":
    main()
