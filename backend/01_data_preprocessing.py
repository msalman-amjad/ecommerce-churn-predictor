"""Build time-ordered customer cohorts from the UCI Online Retail workbook."""

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
LOOKBACK_DAYS = 180
HORIZON_DAYS = 90
CUTOFFS = {"train": "2011-06-01", "test": "2011-09-01"}


def load_purchases(workbook):
    columns = ["InvoiceNo", "Quantity", "InvoiceDate", "UnitPrice", "CustomerID"]
    rows = pd.read_excel(workbook, usecols=columns).dropna(subset=columns)
    rows["InvoiceNo"] = rows["InvoiceNo"].astype(str)
    rows = rows.loc[
        (rows["Quantity"] > 0)
        & (rows["UnitPrice"] > 0)
        & ~rows["InvoiceNo"].str.upper().str.startswith("C")
    ].copy()
    rows["line_total"] = rows["Quantity"] * rows["UnitPrice"]
    return rows


def build_cohort(purchases, cutoff):
    start = cutoff - pd.Timedelta(days=LOOKBACK_DAYS)
    end = cutoff + pd.Timedelta(days=HORIZON_DAYS)
    dates = purchases["InvoiceDate"]
    if dates.min().normalize() > start or dates.max().normalize() < end:
        raise ValueError(f"The workbook does not cover the full cohort window for {cutoff.date()}.")
    history = purchases.loc[(dates >= start) & (dates < cutoff)]
    future = purchases.loc[(dates >= cutoff) & (dates < end)]
    customers = history.groupby("CustomerID").agg(
        last_purchase=("InvoiceDate", "max"),
        order_count=("InvoiceNo", "nunique"),
        total_spend=("line_total", "sum"),
    )
    customers["days_since_purchase"] = (cutoff - customers.pop("last_purchase")).dt.days
    customers["inactive_next_90_days"] = (~customers.index.isin(future["CustomerID"])).astype(int)
    return customers


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="The official Online Retail.xlsx workbook")
    parser.add_argument("--output", type=Path, default=ROOT / "customer_cohorts.csv")
    args = parser.parse_args()
    purchases = load_purchases(args.workbook)
    cohorts = []
    for split, day in CUTOFFS.items():
        cohort = build_cohort(purchases, pd.Timestamp(day))
        cohort["split"] = split
        cohorts.append(cohort)
        print(f"{split}: {len(cohort):,} customers at {day}")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    pd.concat(cohorts).to_csv(args.output, index=False)


if __name__ == "__main__":
    main()
