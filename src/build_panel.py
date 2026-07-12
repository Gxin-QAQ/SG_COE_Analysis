#!/usr/bin/env python3
# Build the COE panel from raw data.gov.sg bidding records.
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_FILE = PROJECT_ROOT / "data" / "raw" / "coe_bidding_results.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = PROCESSED_DIR / "coe_panel.csv"


def clean_numeric(series):
    # Raw COE CSV uses commas as thousand separators; strip them before casting.
    return (
        series.astype(str)
        .str.replace(",", "", regex=False)
        .replace("-", np.nan)
        .astype(float)
        .astype("Int64")
    )


def build_panel():
    df = pd.read_csv(RAW_FILE, encoding="utf-8-sig")

    # Clean numeric columns
    numeric_cols = ["quota", "bids_success", "bids_received", "premium"]
    for col in numeric_cols:
        df[col] = clean_numeric(df[col])

    # Parse month / bidding exercise
    df["month_dt"] = pd.to_datetime(df["month"], format="%Y-%m")
    df["year"] = df["month_dt"].dt.year
    df["month_num"] = df["month_dt"].dt.month
    df["bidding_no"] = df["bidding_no"].astype(int)

    # Continuous time index: year + (month-1)/12 + (bidding_no-1)/24
    df["period"] = (
        df["year"]
        + (df["month_num"] - 1) / 12
        + (df["bidding_no"] - 1) / 24
    )

    # Derived variables
    df["ln_premium"] = np.log(df["premium"].clip(lower=1))
    df["ln_quota"] = np.log(df["quota"].clip(lower=1))
    df["excess_demand"] = df["bids_received"] / df["quota"].clip(lower=1)
    df["ln_excess_demand"] = np.log(df["excess_demand"].clip(lower=1))
    df["success_rate"] = df["bids_success"] / df["bids_received"].clip(lower=1)

    # 2022-May category redefinition for electric vehicles (regime change)
    df["post_2022_may"] = (
        (df["year"] > 2022)
        | ((df["year"] == 2022) & (df["month_num"] >= 5))
    ).astype(int)

    # COVID / supply shock period (2020-2021 had compressed quotas)
    df["covid_period"] = df["year"].isin([2020, 2021]).astype(int)

    # Tightening cycle (2022-2024, visible quota compression across A/B/E)
    df["tightening_cycle"] = df["year"].isin([2022, 2023, 2024]).astype(int)

    return df


def main():
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df = build_panel()
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Built panel: {len(df):,} rows, {df['vehicle_class'].nunique()} categories")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
