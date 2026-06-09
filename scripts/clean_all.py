"""
clean_all.py
============
Day 2 — Mutual Fund Analytics Project
Cleans all remaining 8 datasets (everything except nav_history
and investor_transactions which have their own scripts).
Saves all cleaned files to data/processed/

Author : Bluestock MF Capstone
"""

import os
import pandas as pd
import numpy as np

RAW       = os.path.join("data", "raw")
PROCESSED = os.path.join("data", "processed")
os.makedirs(PROCESSED, exist_ok=True)

SEP = "=" * 60


def save(df, filename):
    path = os.path.join(PROCESSED, filename)
    df.to_csv(path, index=False)
    print(f"  ✅ Saved → {path}  ({len(df):,} rows)")
    return df


# ── 1. Fund Master ────────────────────────────────────────
print(f"\n{SEP}\n  01 — Fund Master\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "01_fund_master.csv"))
df["launch_date"] = pd.to_datetime(df["launch_date"], errors="coerce")
df["expense_ratio_pct"] = pd.to_numeric(df["expense_ratio_pct"], errors="coerce")
df["exit_load_pct"]     = pd.to_numeric(df["exit_load_pct"],     errors="coerce")
# Validate expense ratio in realistic range
out_of_range = df[(df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5)]
if len(out_of_range):
    print(f"  ⚠  {len(out_of_range)} funds with unusual expense ratio:")
    print(out_of_range[["scheme_name","expense_ratio_pct"]].to_string())
df = df.drop_duplicates()
print(f"  Unique fund houses : {df['fund_house'].nunique()}")
print(f"  Unique categories  : {df['category'].nunique()}")
save(df, "clean_fund_master.csv")


# ── 2. AUM by Fund House ──────────────────────────────────
print(f"\n{SEP}\n  03 — AUM by Fund House\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "03_aum_by_fund_house.csv"))
df = df.drop_duplicates()
# Check for negative AUM
neg = (df.select_dtypes(include=[np.number]) < 0).any().any()
print(f"  Negative values found : {neg}")
save(df, "clean_aum_by_fund_house.csv")


# ── 3. Monthly SIP Inflows ───────────────────────────────
print(f"\n{SEP}\n  04 — Monthly SIP Inflows\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "04_monthly_sip_inflows.csv"))
df = df.drop_duplicates()
print(f"  Months covered : {len(df)}")
print(f"  Max SIP inflow : Rs.{df['sip_inflow_crore'].max():,.0f} crore")
save(df, "clean_monthly_sip_inflows.csv")


# ── 4. Category Inflows ──────────────────────────────────
print(f"\n{SEP}\n  05 — Category Inflows\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "05_category_inflows.csv"))
df = df.drop_duplicates()
print(f"  Unique categories : {df['category'].nunique()}")
save(df, "clean_category_inflows.csv")


# ── 5. Industry Folio Count ──────────────────────────────
print(f"\n{SEP}\n  06 — Industry Folio Count\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "06_industry_folio_count.csv"))
df = df.drop_duplicates()
save(df, "clean_industry_folio_count.csv")


# ── 6. Scheme Performance ────────────────────────────────
print(f"\n{SEP}\n  07 — Scheme Performance\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "07_scheme_performance.csv"))
numeric_cols = ["return_1yr_pct","return_3yr_pct","return_5yr_pct",
                "sharpe_ratio","sortino_ratio","alpha","beta",
                "std_dev_ann_pct","max_drawdown_pct"]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
# Flag negative Sharpe ratios (poor risk-adjusted performance)
neg_sharpe = df[df["sharpe_ratio"] < 0]
if len(neg_sharpe):
    print(f"  ⚠  {len(neg_sharpe)} funds with negative Sharpe ratio (underperformers)")
df = df.drop_duplicates()
save(df, "clean_scheme_performance.csv")


# ── 7. Portfolio Holdings ────────────────────────────────
print(f"\n{SEP}\n  09 — Portfolio Holdings\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "09_portfolio_holdings.csv"))
df = df.drop_duplicates()
print(f"  Unique stocks  : {df['stock_symbol'].nunique()}")
print(f"  Unique sectors : {df['sector'].nunique()}")
save(df, "clean_portfolio_holdings.csv")


# ── 8. Benchmark Indices ─────────────────────────────────
print(f"\n{SEP}\n  10 — Benchmark Indices\n{SEP}")
df = pd.read_csv(os.path.join(RAW, "10_benchmark_indices.csv"))
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.sort_values("date").reset_index(drop=True)
df = df.drop_duplicates()
print(f"  Date range     : {df['date'].min().date()} → {df['date'].max().date()}")
print(f"  Unique indices : {df['index_name'].nunique()}")
save(df, "clean_benchmark_indices.csv")


print(f"\n{SEP}")
print("  All datasets cleaned and saved to data/processed/")
print(SEP + "\n")
