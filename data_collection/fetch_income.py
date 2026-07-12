#!/usr/bin/env python3
"""
Fetch Singapore median income data from data.gov.sg
====================================================

Source: https://data.gov.sg/datasets/d_9cd9c40f22a4e45cac8f8b9d895fd5ce/view
Agency: Ministry of Manpower (MOM)
Dataset: Median Gross Monthly Income From Employment of Full-Time Employed Residents
Coverage: 2001-2025 (annual, June reference period)
License: Singapore Open Data Licence

Usage:
    python data_collection/fetch_income.py

Output:
    data/raw/median_income.csv
"""

import requests
import pandas as pd
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "median_income.csv"

DATASET_ID = "d_9cd9c40f22a4e45cac8f8b9d895fd5ce"
API_URL = "https://data.gov.sg/api/action/datastore_search"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading median income dataset from data.gov.sg ...")
    print(f"Dataset ID: {DATASET_ID}")

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json",
    }
    params = {"resource_id": DATASET_ID, "limit": 1000}

    for attempt in range(3):
        try:
            resp = requests.get(API_URL, params=params, headers=headers, timeout=60)
            resp.raise_for_status()
            break
        except Exception as e:
            print(f"  Attempt {attempt + 1} failed: {e}")
            if attempt < 2:
                time.sleep(2)
            else:
                raise

    data = resp.json()

    if not data.get("success"):
        raise RuntimeError(f"data.gov.sg API error: {data}")

    records = data["result"]["records"]
    df = pd.DataFrame(records)
    print(f"Total records downloaded: {len(df)}")

    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
