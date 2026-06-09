"""
data_ingestion.py
=================
Day 1 — Mutual Fund Analytics Project
Loads all 10 provided CSV datasets, profiles each one, and runs data quality checks.

Author : Claude / Anthropic
Date   : 2026-06-02
"""

import os
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────
# 0.  Configuration
# ─────────────────────────────────────────────
RAW_DIR       = "data/raw"
PROCESSED_DIR = "data/processed"
os.makedirs(PROCESSED_DIR, exist_ok=True)

# All 10 provided CSV datasets
DATASETS = {
    "fund_master":          "01_fund_master.csv",
    "nav_history":          "02_nav_history.csv",
    "aum_by_fund_house":    "03_aum_by_fund_house.csv",
    "monthly_sip_inflows":  "04_monthly_sip_inflows.csv",
    "category_inflows":     "05_category_inflows.csv",
    "industry_folio_count": "06_industry_folio_count.csv",
    "scheme_performance":   "07_scheme_performance.csv",
    "investor_transactions":"08_investor_transactions.csv",
    "portfolio_holdings":   "09_portfolio_holdings.csv",
    "benchmark_indices":    "10_benchmark_indices.csv",
}

SEPARATOR = "=" * 70


# ─────────────────────────────────────────────
# 1.  Load & Profile each dataset
# ─────────────────────────────────────────────
def load_and_profile(name: str, filename: str) -> pd.DataFrame:
    """Load a CSV, print shape / dtypes / head, note anomalies."""
    path = os.path.join(RAW_DIR, filename)

    if not os.path.exists(path):
        print(f"[WARNING] File not found: {path}")
        return pd.DataFrame()

    df = pd.read_csv(path)

    print(f"\n{SEPARATOR}")
    print(f"  DATASET : {name}")
    print(f"  FILE    : {filename}")
    print(SEPARATOR)

    # Shape
    print(f"\n▶ Shape : {df.shape[0]:,} rows  ×  {df.shape[1]} columns")

    # Dtypes
    print("\n▶ Data Types:")
    print(df.dtypes.to_string())

    # Head
    print("\n▶ Head (5 rows):")
    print(df.head().to_string())

    # Null analysis
    nulls = df.isnull().sum()
    if nulls.any():
        print("\n▶ Null Counts (columns with nulls only):")
        print(nulls[nulls > 0].to_string())
    else:
        print("\n▶ Nulls : None detected ✓")

    # Duplicates
    dups = df.duplicated().sum()
    print(f"\n▶ Duplicate Rows : {dups:,}")

    # Anomaly checks
    anomalies = []
    for col in df.select_dtypes(include=[np.number]).columns:
        if (df[col] < 0).any():
            anomalies.append(f"  ⚠  '{col}' contains negative values")
    if "nav" in df.columns and (df["nav"] == 0).any():
        anomalies.append("  ⚠  'nav' column contains zero values")
    if "amount_inr" in df.columns and (df["amount_inr"] == 0).any():
        anomalies.append("  ⚠  'amount_inr' column contains zero values")

    if anomalies:
        print("\n▶ Anomalies:")
        print("\n".join(anomalies))
    else:
        print("\n▶ Anomalies : None detected ✓")

    return df


# ─────────────────────────────────────────────
# 2.  Fund Master Exploration
# ─────────────────────────────────────────────
def explore_fund_master(fm: pd.DataFrame) -> None:
    print(f"\n{SEPARATOR}")
    print("  FUND MASTER — Exploration")
    print(SEPARATOR)

    print(f"\n▶ Unique Fund Houses ({fm['fund_house'].nunique()}):")
    for h in sorted(fm["fund_house"].unique()):
        print(f"    {h}")

    print(f"\n▶ Unique Categories ({fm['category'].nunique()}):")
    print(fm["category"].value_counts().to_string())

    print(f"\n▶ Unique Sub-Categories ({fm['sub_category'].nunique()}):")
    print(fm["sub_category"].value_counts().to_string())

    print(f"\n▶ Risk Grades ({fm['risk_category'].nunique()}):")
    print(fm["risk_category"].value_counts().to_string())

    print(f"\n▶ Plans:")
    print(fm["plan"].value_counts().to_string())

    print(f"\n▶ AMFI Scheme Code Range:")
    print(f"    Min   : {fm['amfi_code'].min()}")
    print(f"    Max   : {fm['amfi_code'].max()}")
    print(f"    Count : {fm['amfi_code'].nunique()} unique codes")

    print(f"\n▶ SEBI Category Code Distribution:")
    print(fm["sebi_category_code"].value_counts().to_string())


# ─────────────────────────────────────────────
# 3.  AMFI Code Validation
# ─────────────────────────────────────────────
def validate_amfi_codes(fm: pd.DataFrame, nav: pd.DataFrame) -> None:
    print(f"\n{SEPARATOR}")
    print("  AMFI CODE VALIDATION")
    print(SEPARATOR)

    master_codes = set(fm["amfi_code"].unique())
    nav_codes    = set(nav["amfi_code"].unique())
    missing      = master_codes - nav_codes
    extra        = nav_codes - master_codes

    print(f"\n  Codes in fund_master     : {len(master_codes):>6,}")
    print(f"  Codes in nav_history     : {len(nav_codes):>6,}")
    print(f"  Master codes missing NAV : {len(missing):>6,}")
    print(f"  NAV codes not in master  : {len(extra):>6,}")

    if missing:
        print(f"\n  ⚠  AMFI codes in master but missing from nav_history:")
        for code in sorted(missing):
            scheme = fm[fm["amfi_code"] == code]["scheme_name"].values[0]
            print(f"       {code}  →  {scheme}")
    else:
        print("\n  ✓  All fund_master AMFI codes are present in nav_history.")

    if extra:
        print(f"\n  ⚠  AMFI codes in nav_history but NOT in fund_master: {sorted(extra)}")
    else:
        print("  ✓  No extra codes in nav_history outside fund_master.")


# ─────────────────────────────────────────────
# 4.  Data Quality Summary
# ─────────────────────────────────────────────
def print_quality_summary(dataframes: dict) -> None:
    print(f"\n{SEPARATOR}")
    print("  DATA QUALITY SUMMARY")
    print(SEPARATOR)

    total_rows  = sum(df.shape[0] for df in dataframes.values() if not df.empty)
    total_nulls = sum(df.isnull().sum().sum() for df in dataframes.values() if not df.empty)
    total_dups  = sum(df.duplicated().sum() for df in dataframes.values() if not df.empty)
    loaded      = sum(1 for df in dataframes.values() if not df.empty)

    print(f"""
  ┌──────────────────────────────────────────────┐
  │  Datasets Loaded              : {loaded:>4} / 10      │
  │  Total Rows                   : {total_rows:>12,}  │
  │  Total Null Cells             : {int(total_nulls):>12,}  │
  │  Total Duplicate Rows         : {int(total_dups):>12,}  │
  │  Data Quality Score           : {'PASS ✓' if total_nulls == 0 and total_dups == 0 else 'REVIEW ⚠':>12}  │
  └──────────────────────────────────────────────┘
    """)

    print("  Per-dataset row counts:")
    for name, df in dataframes.items():
        status = f"{df.shape[0]:>8,} rows" if not df.empty else "   NOT FOUND"
        print(f"    {name:<25} {status}")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────
def main():
    print("\n" + SEPARATOR)
    print("  MUTUAL FUND ANALYTICS — Day 1: Data Ingestion")
    print(SEPARATOR)

    # Load all 10 datasets
    dataframes = {}
    for name, filename in DATASETS.items():
        dataframes[name] = load_and_profile(name, filename)

    # Fund master deep-dive
    fm  = dataframes.get("fund_master", pd.DataFrame())
    nav = dataframes.get("nav_history", pd.DataFrame())

    if not fm.empty:
        explore_fund_master(fm)

    # AMFI code validation
    if not fm.empty and not nav.empty:
        validate_amfi_codes(fm, nav)

    # Overall quality summary
    print_quality_summary(dataframes)

    print(f"\n{SEPARATOR}")
    print("  Data ingestion complete. All 10 datasets profiled.")
    print(SEPARATOR + "\n")


if __name__ == "__main__":
    main()
