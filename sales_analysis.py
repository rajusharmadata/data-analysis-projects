#!/usr/bin/env python3
"""
Small, runnable data-analysis example: sample shop sales.

The dataset in data/sample_sales.csv is generated sample data (not real
sales) so the analysis is reproducible anywhere. Regenerate it with:

    python sales_analysis.py --generate

Run the analysis with:

    python sales_analysis.py
"""

import argparse
import random
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "sample_sales.csv"

PRODUCTS = {
    "Notebook": 120,
    "Pen": 40,
    "Backpack": 899,
    "Water Bottle": 299,
    "Headphones": 1499,
}
CITIES = ["Delhi", "Noida", "Gurugram", "Meerut"]


def generate_sample_data(rows: int = 60) -> pd.DataFrame:
    """Deterministic sample sales data (fixed seed -> same CSV every time)."""
    rng = random.Random(42)
    records = []
    for order_id in range(1, rows + 1):
        product = rng.choice(list(PRODUCTS))
        quantity = rng.randint(1, 5)
        records.append(
            {
                "order_id": order_id,
                "date": f"2026-01-{rng.randint(1, 28):02d}",
                "city": rng.choice(CITIES),
                "product": product,
                "quantity": quantity,
                "unit_price_inr": PRODUCTS[product],
            }
        )
    df = pd.DataFrame(records)
    df["revenue_inr"] = df["quantity"] * df["unit_price_inr"]
    return df.sort_values(["date", "order_id"]).reset_index(drop=True)


def analyse(df: pd.DataFrame) -> None:
    print(f"Rows: {len(df)}  |  Orders: {df['order_id'].nunique()}")
    print(f"Total revenue: Rs {df['revenue_inr'].sum():,}")
    print(f"Average order value: Rs {df['revenue_inr'].mean():,.2f}")
    print("\nRevenue by product:")
    print(df.groupby("product")["revenue_inr"].sum().sort_values(ascending=False).to_string())
    print("\nRevenue by city:")
    print(df.groupby("city")["revenue_inr"].sum().sort_values(ascending=False).to_string())
    print("\nUnits sold by product:")
    print(df.groupby("product")["quantity"].sum().sort_values(ascending=False).to_string())
    best = df.loc[df["revenue_inr"].idxmax()]
    print(
        f"\nLargest single order: #{int(best['order_id'])} "
        f"({best['product']} x{int(best['quantity'])} in {best['city']}, "
        f"Rs {int(best['revenue_inr']):,})"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--generate",
        action="store_true",
        help="regenerate data/sample_sales.csv from the fixed seed, then analyse it",
    )
    args = parser.parse_args()

    if args.generate or not DATA_PATH.exists():
        DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        generate_sample_data().to_csv(DATA_PATH, index=False)
        print(f"Wrote sample data to {DATA_PATH}")

    df = pd.read_csv(DATA_PATH, parse_dates=["date"])
    assert not df.empty, "sample_sales.csv is empty"
    assert (df["revenue_inr"] == df["quantity"] * df["unit_price_inr"]).all()
    analyse(df)


if __name__ == "__main__":
    main()
