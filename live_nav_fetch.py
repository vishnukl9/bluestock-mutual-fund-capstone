"""
live_nav_fetch.py
=================
Day 1 - Mutual Fund Analytics Project
Fetch live NAV data from mfapi.in for 6 key schemes and save as CSVs.

API    : https://api.mfapi.in/mf/{scheme_code}
Author : Claude / Anthropic
Date   : 2026-06-02
"""

import os
import time
import requests
import pandas as pd
from datetime import datetime
from typing import Optional, Dict

# -------------------------------------------------
# Configuration
# -------------------------------------------------
BASE_URL = "https://api.mfapi.in/mf"
RAW_DIR  = "data/raw"
os.makedirs(RAW_DIR, exist_ok=True)

SCHEMES = {
    125497: "HDFC Top 100 Fund Direct Plan Growth",
    119551: "SBI Bluechip Fund Direct Plan Growth",
    120503: "ICICI Pru Bluechip Fund Direct Growth",
    118632: "Nippon India Large Cap Fund Direct",
    119092: "Axis Bluechip Fund Direct Plan Growth",
    120841: "Kotak Bluechip Fund Direct Growth",
}

REQUEST_TIMEOUT = 15   # seconds
RETRY_LIMIT     = 3
BACKOFF_BASE    = 2    # exponential backoff multiplier


# -------------------------------------------------
# Helpers
# -------------------------------------------------
def fetch_with_retry(url, retries=RETRY_LIMIT):
    # type: (str, int) -> Optional[dict]
    """GET a URL with exponential backoff retries. Returns parsed JSON or None."""
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(url, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.HTTPError as e:
            print("    HTTP Error [{}]: {}".format(resp.status_code, e))
        except requests.exceptions.ConnectionError:
            print("    Connection error on attempt {}/{}".format(attempt, retries))
        except requests.exceptions.Timeout:
            print("    Timeout on attempt {}/{}".format(attempt, retries))
        except ValueError:
            print("    JSON decode error - response was not valid JSON")
            return None

        if attempt < retries:
            wait = BACKOFF_BASE ** attempt
            print("    Retrying in {}s ...".format(wait))
            time.sleep(wait)

    return None


def parse_nav_response(code, payload):
    # type: (int, dict) -> pd.DataFrame
    """Parse mfapi.in JSON response into a tidy DataFrame."""
    meta = payload.get("meta", {})
    data = payload.get("data", [])

    rows = []
    for entry in data:
        try:
            nav_val = float(entry.get("nav", "nan"))
        except ValueError:
            nav_val = float("nan")

        rows.append({
            "scheme_code":  code,
            "scheme_name":  meta.get("scheme_name", SCHEMES.get(code, "Unknown")),
            "fund_house":   meta.get("fund_house", ""),
            "scheme_type":  meta.get("scheme_type", ""),
            "date":         entry.get("date", ""),
            "nav":          nav_val,
        })

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y", errors="coerce")
    df.sort_values("date", inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df


def fetch_scheme(code, name):
    # type: (int, str) -> Optional[pd.DataFrame]
    """Fetch NAV history for one scheme. Returns DataFrame or None on failure."""
    url = "{}/{}".format(BASE_URL, code)
    print("\n  Fetching scheme {} - {}".format(code, name))
    print("    URL: {}".format(url))

    payload = fetch_with_retry(url)
    if payload is None:
        print("    FAILED to fetch scheme {}".format(code))
        return None

    df = parse_nav_response(code, payload)
    print("    Received {:,} NAV records".format(len(df)))

    if not df.empty:
        latest = df.iloc[-1]
        print("    Latest NAV : Rs.{:.4f}  ({})".format(
            latest["nav"],
            latest["date"].strftime("%d-%m-%Y") if pd.notnull(latest["date"]) else "N/A"
        ))

    return df


def save_raw_csv(df, code):
    # type: (pd.DataFrame, int) -> str
    """Save a NAV DataFrame as CSV. Returns file path."""
    path = os.path.join(RAW_DIR, "live_nav_{}.csv".format(code))
    out  = df.copy()
    out["date"] = out["date"].dt.strftime("%d-%m-%Y")
    out.to_csv(path, index=False)
    return path


def print_summary(results):
    # type: (dict) -> None
    """Print a fetch-run summary table."""
    print("\n" + "=" * 65)
    print("  LIVE NAV FETCH - SUMMARY")
    print("=" * 65)
    print("  {:<10} {:<10} {:>10}  {:>14}  {}".format(
        "Code", "Status", "Records", "Latest NAV", "Latest Date"))
    print("  " + "-" * 60)

    for code, df in results.items():
        if df is None or df.empty:
            print("  {:<10} {:<10} {:>10}  {:>14}".format(
                code, "FAILED", "-", "-"))
        else:
            latest = df.iloc[-1]
            date_str = latest["date"].strftime("%d-%m-%Y") if pd.notnull(latest["date"]) else "N/A"
            print("  {:<10} {:<10} {:>10,}  Rs.{:>10,.4f}  {}".format(
                code, "OK", len(df), latest["nav"], date_str))

    succeeded = sum(1 for df in results.values() if df is not None and not df.empty)
    failed    = len(results) - succeeded
    print("  " + "-" * 60)
    print("  Schemes fetched successfully : {}".format(succeeded))
    print("  Schemes failed               : {}".format(failed))
    print("=" * 65 + "\n")


# -------------------------------------------------
# Main
# -------------------------------------------------
def main():
    print("\n" + "=" * 65)
    print("  MUTUAL FUND ANALYTICS - Live NAV Fetcher")
    print("  Run at : {}".format(datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    print("=" * 65)

    results     = {}
    saved_paths = []

    for code, name in SCHEMES.items():
        df = fetch_scheme(code, name)
        results[code] = df

        if df is not None and not df.empty:
            path = save_raw_csv(df, code)
            saved_paths.append(path)
            print("    Saved -> {}".format(path))

    print_summary(results)

    # Save combined CSV with all schemes
    all_dfs = [df for df in results.values() if df is not None and not df.empty]
    if all_dfs:
        combined = pd.concat(all_dfs, ignore_index=True)
        combined["date"] = combined["date"].dt.strftime("%d-%m-%Y")
        combined_path = os.path.join(RAW_DIR, "live_nav_all_schemes.csv")
        combined.to_csv(combined_path, index=False)
        print("  Combined CSV saved -> {}  ({:,} rows)".format(
            combined_path, len(combined)))

    print("\n  Live NAV fetch complete.\n")


if __name__ == "__main__":
    main()
