#!/usr/bin/env python3
"""
Fetch Singapore COE Bidding Results from data.gov.sg
======================================================

Source: LTA dataset d_69b3380ad7e51aff3a7dcc84eba52b8a
Coverage: 2010-01 to 2026-07, 2 bidding exercises per month
Output: data/raw/coe_bidding_results.csv

The dataset is small (~2k rows) but we paginate anyway in case it grows.
"""

import os
import sys
import requests
import pandas as pd
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
OUTPUT_FILE = RAW_DIR / "coe_bidding_results.csv"

DATASET_ID = "d_69b3380ad7e51aff3a7dcc84eba52b8a"
API_URL = "https://data.gov.sg/api/action/datastore_search"


def fetch_all_records(resource_id: str, batch_size: int = 5000) -> pd.DataFrame:
    """Paginate through the data.gov.sg datastore API and return all records."""
    records = []
    offset = 0
    session = requests.Session()
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json",
    }

    while True:
        params = {
            "resource_id": resource_id,
            "limit": batch_size,
            "offset": offset,
        }
        for attempt in range(3):
            try:
                resp = session.get(API_URL, params=params, headers=headers, timeout=60)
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

        batch = data["result"].get("records", [])
        if not batch:
            break

        records.extend(batch)
        offset += len(batch)

        total = data["result"].get("total")
        if total and offset >= total:
            break

        print(f"  Fetched {len(batch):5d} records (offset {offset:5d}) ...")

    return pd.DataFrame(records)


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Downloading COE dataset from data.gov.sg ...")
    print(f"Dataset ID: {DATASET_ID}")

    df = fetch_all_records(DATASET_ID, batch_size=5000)
    print(f"Total records downloaded: {len(df)}")

    # Persist raw data
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    print(f"Saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
