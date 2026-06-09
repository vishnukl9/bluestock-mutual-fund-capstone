"""
clean_transactions.py
=====================
Day 2 — Mutual Fund Analytics Project
Cleans the raw investor transactions dataset:
  - Parses dates to datetime
  - Standardises transaction_type values
  - Validates amount > 0
  - Checks KYC status values
  - Removes duplicates
  - Saves cleaned output to data/processed/

Author : Bluestock MF Capstone
"""

import os
import pandas as pd

# ── Paths ────────────────────────────────────────────────
INPUT_PATH  = os.path.join("data", "raw",       "08_investor_transactions.csv")
OUTPUT_PATH = os.path.join("data", "processed", "clean_transactions.csv")

# ── Load ─────────────────────────────────────────────────
print("\n── Loading raw investor transactions ──")
df = pd.read_csv(INPUT_PATH)
print(f"  Raw shape : {df.shape[0]:,} rows × {df.shape[1]} columns")

# ── Clean ────────────────────────────────────────────────
print("\n── Cleaning ──")

# 1. Parse transaction_date to datetime
df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
invalid_dates = df["transaction_date"].isna().sum()
if invalid_dates:
    print(f"  ⚠  {invalid_dates} rows with bad dates — dropping")
    df = df.dropna(subset=["transaction_date"])
print("  ✓ Dates parsed")

# 2. Standardise transaction_type (strip spaces, title-case)
df["transaction_type"] = df["transaction_type"].str.strip().str.title()
valid_types = {"Sip", "Lumpsum", "Redemption"}
invalid_types = df[~df["transaction_type"].isin(valid_types)]
if len(invalid_types):
    print(f"  ⚠  {len(invalid_types)} rows with unexpected transaction_type — dropping")
    df = df[df["transaction_type"].isin(valid_types)]
print(f"  ✓ Transaction types standardised: {df['transaction_type'].unique().tolist()}")

# 3. Remove rows where amount is zero or negative
before = len(df)
df = df[df["amount_inr"] > 0]
print(f"  ✓ Removed {before - len(df)} rows with amount ≤ 0")

# 4. Check KYC status values
kyc_vals = df["kyc_status"].unique()
print(f"  ✓ KYC status values found: {kyc_vals.tolist()}")

# 5. Drop duplicates
before = len(df)
df = df.drop_duplicates()
print(f"  ✓ Dropped {before - len(df)} duplicate rows")

# ── Final check ───────────────────────────────────────────
print(f"\n  Clean shape  : {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"  Date range   : {df['transaction_date'].min().date()}  →  {df['transaction_date'].max().date()}")
print(f"  Unique investors : {df['investor_id'].nunique():,}")
print(f"  Remaining nulls  : {df.isnull().sum().sum()}")

# ── Save ─────────────────────────────────────────────────
df.to_csv(OUTPUT_PATH, index=False)
print(f"\n  ✅ Saved → {OUTPUT_PATH}\n")
