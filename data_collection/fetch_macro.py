#!/usr/bin/env python3
"""
Fetch Singapore macroeconomic control variables from data.gov.sg
=========================================================

Downloads annual macro indicators used as demand-side controls in the COE analysis:
  - GDP at current market prices (SingStat)
  - Total population (SingStat)

The existing `median_income.csv` (MOM) is also used as a control variable, but it is
downloaded separately by `fetch_income.py`.

Outputs:
    data/raw/macro_controls.csv
"""

import time
import requests
import pandas as pd
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "macro_controls.csv"

API_URL = "https://data.gov.sg/api/action/datastore_search"

GDP_DATASET_ID = "d_d0db56a7c201c9a1e42c846d4fe6da8f"
POP_DATASET_ID = "d_3d227e5d9fdec73f3bcadce671c333a6"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
}


def fetch_wide_dataset(dataset_id: str, retries: int = 3) -> pd.DataFrame:
    """Download a data.gov.sg dataset stored in wide format (columns = years)."""
    session = requests.Session()
    params = {"resource_id": dataset_id, "limit": 2000}
    for attempt in range(retries):
        try:
            resp = session.get(API_URL, params=params, headers=HEADERS, timeout=60)
            resp.raise_for_status()
            data = resp.json()
            if not data.get("success"):
                raise RuntimeError(f"data.gov.sg API error: {data}")
            return pd.DataFrame(data["result"]["records"])
        except Exception as e:
            print(f"  Attempt {attempt + 1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(2)
            else:
                raise


def extract_series(df: pd.DataFrame, series_name: str, value_name: str) -> pd.DataFrame:
    """Extract one row from a wide-format dataset and melt it to long format."""
    row = df[df["DataSeries"] == series_name]
    if row.empty:
        raise ValueError(f"Series '{series_name}' not found in dataset")

    # Year columns are all columns except metadata
    year_cols = [c for c in df.columns if c not in ["_id", "DataSeries"]]
    values = row[year_cols].iloc[0]

    out = pd.DataFrame({
        "year": [int(c) for c in year_cols],
        value_name: values.values,
    })
    # data.gov.sg sometimes uses 'na' for missing values
    out[value_name] = pd.to_numeric(out[value_name].replace("na", pd.NA), errors="coerce")
    return out


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print("Downloading macroeconomic control variables from data.gov.sg ...")

    gdp_df = fetch_wide_dataset(GDP_DATASET_ID)
    gdp = extract_series(gdp_df, "GDP At Current Market Prices", "gdp_current_millions")

    pop_df = fetch_wide_dataset(POP_DATASET_ID)
    pop = extract_series(pop_df, "Total Population", "total_population")

    macro = gdp.merge(pop, on="year", how="outer")
    macro = macro.sort_values("year").reset_index(drop=True)

    macro.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Saved {len(macro)} rows to {OUTPUT_FILE}")
    print(macro.tail(10).to_string(index=False))


if __name__ == "__main__":
    main()
