"""
clean_nav.py
============
Day 2 — Mutual Fund Analytics Project
Cleans the raw NAV history dataset:
  - Parses dates to datetime
  - Sorts by amfi_code + date
  - Forward-fills missing NAV values (weekends/holidays)
  - Removes duplicates
  - Removes invalid NAV rows (nav <= 0)
  - Saves cleaned output to data/processed/

Author : Bluestock MF Capstone
"""

import os
import pandas as pd

# ── Paths ────────────────────────────────────────────────
INPUT_PATH  = os.path.join("data", "raw",       "02_nav_history.csv")
OUTPUT_PATH = os.path.join("data", "processed", "clean_nav.csv")

# ── Load ─────────────────────────────────────────────────
print("\n── Loading raw NAV history ──")
df = pd.read_csv(INPUT_PATH)
print(f"  Raw shape : {df.shape[0]:,} rows × {df.shape[1]} columns")

# ── Clean ────────────────────────────────────────────────
print("\n── Cleaning ──")

# 1. Parse date column to proper datetime type
df["date"] = pd.to_datetime(df["date"], errors="coerce")
invalid_dates = df["date"].isna().sum()
if invalid_dates:
    print(f"  ⚠  {invalid_dates} rows had unparseable dates — dropping them")
    df = df.dropna(subset=["date"])

# 2. Sort by fund code then by date (oldest first)
df = df.sort_values(["amfi_code", "date"]).reset_index(drop=True)
print("  ✓ Sorted by amfi_code + date")

# 3. Forward-fill missing NAV values within each fund
#    (handles weekends, public holidays where NAV is not published)
df["nav"] = df.groupby("amfi_code")["nav"].ffill()
print("  ✓ Forward-filled missing NAV values")

# 4. Drop exact duplicate rows
before = len(df)
df = df.drop_duplicates()
dropped_dups = before - len(df)
print(f"  ✓ Dropped {dropped_dups} duplicate rows")

# 5. Remove rows where NAV is zero or negative (data error)
before = len(df)
df = df[df["nav"] > 0]
dropped_invalid = before - len(df)
print(f"  ✓ Removed {dropped_invalid} rows with NAV ≤ 0")

# ── Final check ───────────────────────────────────────────
null_count = df.isnull().sum().sum()
print(f"\n  Remaining nulls : {null_count}")
print(f"  Clean shape     : {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"  Date range      : {df['date'].min().date()}  →  {df['date'].max().date()}")
print(f"  Unique funds    : {df['amfi_code'].nunique()}")

# ── Save ─────────────────────────────────────────────────
df.to_csv(OUTPUT_PATH, index=False)
print(f"\n  ✅ Saved → {OUTPUT_PATH}\n")
