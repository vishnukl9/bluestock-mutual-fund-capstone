"""
04_performance_analytics.py  —  Day 4 Mutual Fund Analytics
Computes all risk/return metrics from NAV history.
Run: python notebooks/04_performance_analytics.py
Author: Bluestock MF Capstone
"""

# ═══════════════════════════════════════════════════════════════════
# CELL 1 — Imports & Setup
# ═══════════════════════════════════════════════════════════════════
import os, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats

warnings.filterwarnings("ignore")
plt.rcParams.update({"figure.facecolor":"white","axes.facecolor":"white",
                     "axes.grid":True,"grid.alpha":0.3,"font.size":11})

PROCESSED = os.path.join("data","processed")
CHARTS    = os.path.join("data","processed","charts")
os.makedirs(CHARTS, exist_ok=True)

# Risk-free rate (RBI repo rate proxy)
RF_ANNUAL = 0.065
RF_DAILY  = RF_ANNUAL / 252

print("Setup complete")
print(f"Risk-free rate : {RF_ANNUAL*100:.1f}% per annum  ({RF_DAILY*100:.4f}% per day)")


# ═══════════════════════════════════════════════════════════════════
# CELL 2 — Load Data
# ═══════════════════════════════════════════════════════════════════
fm   = pd.read_csv(os.path.join(PROCESSED,"clean_fund_master.csv"))
nav  = pd.read_csv(os.path.join(PROCESSED,"clean_nav.csv"), parse_dates=["date"])
perf = pd.read_csv(os.path.join(PROCESSED,"clean_scheme_performance.csv"))
bm   = pd.read_csv(os.path.join(PROCESSED,"clean_benchmark_indices.csv"), parse_dates=["date"])

print(f"\nFunds loaded       : {nav['amfi_code'].nunique()}")
print(f"NAV date range     : {nav['date'].min().date()} to {nav['date'].max().date()}")
print(f"Benchmark indices  : {bm['index_name'].unique().tolist()}")


# ═══════════════════════════════════════════════════════════════════
# CELL 3 — Compute Daily Returns for All Funds
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing daily returns ──")

# Pivot NAV to wide format: rows=date, columns=amfi_code
nav_pivot = (nav.pivot(index="date", columns="amfi_code", values="nav")
               .sort_index())

# Compute daily percentage returns
returns = nav_pivot.pct_change().dropna(how="all")

print(f"Returns matrix shape : {returns.shape}")
print(f"Date range           : {returns.index[0].date()} to {returns.index[-1].date()}")
print(f"Trading days         : {len(returns):,}")

# Save daily returns
returns_out = returns.reset_index()
returns_out.to_csv(os.path.join(PROCESSED,"returns_daily.csv"), index=False)
print("Saved: returns_daily.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 4 — Compute CAGR (1yr, 3yr, 5yr)
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing CAGR ──")

def compute_cagr(nav_series, years):
    """CAGR = (NAV_end / NAV_start) ^ (1/years) - 1"""
    nav_series = nav_series.dropna().sort_index()
    if len(nav_series) < 2:
        return np.nan
    end_date   = nav_series.index[-1]
    start_date = end_date - pd.DateOffset(years=years)
    subset     = nav_series[nav_series.index >= start_date]
    if len(subset) < 2:
        return np.nan
    nav_start = subset.iloc[0]
    nav_end   = subset.iloc[-1]
    n_days    = (subset.index[-1] - subset.index[0]).days
    n_years   = n_days / 365.25
    if n_years <= 0 or nav_start <= 0:
        return np.nan
    return (nav_end / nav_start) ** (1 / n_years) - 1

cagr_records = []
for code in nav_pivot.columns:
    series = nav_pivot[code].dropna()
    cagr_records.append({
        "amfi_code"     : code,
        "cagr_1yr_pct"  : round(compute_cagr(series, 1) * 100, 2),
        "cagr_3yr_pct"  : round(compute_cagr(series, 3) * 100, 2),
        "cagr_5yr_pct"  : round(compute_cagr(series, 5) * 100, 2),
    })

cagr_df = pd.DataFrame(cagr_records)
cagr_df = cagr_df.merge(fm[["amfi_code","scheme_name","fund_house","sub_category"]], on="amfi_code", how="left")
cagr_df.to_csv(os.path.join(PROCESSED,"cagr_report.csv"), index=False)

print(cagr_df[["scheme_name","cagr_1yr_pct","cagr_3yr_pct","cagr_5yr_pct"]].to_string(index=False))
print("\nSaved: cagr_report.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 5 — Compute Sharpe Ratio
# Formula: (mean_daily_excess_return / std_daily_excess_return) x sqrt(252)
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing Sharpe Ratio ──")

sharpe_records = []
for code in returns.columns:
    r = returns[code].dropna()
    if len(r) < 30:
        continue
    excess      = r - RF_DAILY
    mean_excess = excess.mean()
    std_excess  = excess.std()
    sharpe      = (mean_excess / std_excess) * np.sqrt(252) if std_excess > 0 else np.nan
    sharpe_records.append({"amfi_code": code, "sharpe_ratio": round(sharpe, 4)})

sharpe_df = pd.DataFrame(sharpe_records)
sharpe_df = sharpe_df.merge(fm[["amfi_code","scheme_name"]], on="amfi_code", how="left")
sharpe_df.to_csv(os.path.join(PROCESSED,"sharpe_values.csv"), index=False)

top5 = sharpe_df.nlargest(5,"sharpe_ratio")[["scheme_name","sharpe_ratio"]]
print("Top 5 by Sharpe Ratio:")
print(top5.to_string(index=False))
print("\nSaved: sharpe_values.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 6 — Compute Sortino Ratio
# Like Sharpe but std uses ONLY negative return days (downside risk)
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing Sortino Ratio ──")

sortino_records = []
for code in returns.columns:
    r = returns[code].dropna()
    if len(r) < 30:
        continue
    excess          = r - RF_DAILY
    mean_excess     = excess.mean()
    downside        = excess[excess < 0]
    downside_std    = downside.std()
    sortino         = (mean_excess / downside_std) * np.sqrt(252) if downside_std > 0 else np.nan
    sortino_records.append({"amfi_code": code, "sortino_ratio": round(sortino, 4)})

sortino_df = pd.DataFrame(sortino_records)
sortino_df = sortino_df.merge(fm[["amfi_code","scheme_name"]], on="amfi_code", how="left")
sortino_df.to_csv(os.path.join(PROCESSED,"sortino_values.csv"), index=False)
print("Top 5 by Sortino Ratio:")
print(sortino_df.nlargest(5,"sortino_ratio")[["scheme_name","sortino_ratio"]].to_string(index=False))
print("\nSaved: sortino_values.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 7 — Compute Alpha & Beta vs Nifty 100
# Beta  = slope of regression (fund returns vs benchmark returns)
# Alpha = intercept * 252 (annualised excess return)
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing Alpha & Beta ──")

# Get Nifty 100 benchmark returns
nifty100 = bm[bm["index_name"].str.contains("Nifty 100", case=False, na=False)].copy()
if nifty100.empty:
    nifty100 = bm[bm["index_name"].str.contains("Nifty", case=False, na=False)].copy()

nifty100 = nifty100.sort_values("date").set_index("date")
bm_col   = [c for c in nifty100.columns if "close" in c.lower() or "value" in c.lower() or "price" in c.lower()][0]
bm_ret   = nifty100[bm_col].pct_change().dropna()
bm_ret.name = "benchmark"

ab_records = []
for code in returns.columns:
    fund_ret = returns[code].dropna()
    aligned  = pd.concat([fund_ret, bm_ret], axis=1).dropna()
    if len(aligned) < 60:
        continue
    slope, intercept, r_val, p_val, _ = stats.linregress(
        aligned["benchmark"], aligned.iloc[:,0])
    ab_records.append({
        "amfi_code" : code,
        "beta"      : round(slope, 4),
        "alpha_ann" : round(intercept * 252 * 100, 4),  # annualised %
        "r_squared" : round(r_val**2, 4),
    })

ab_df = pd.DataFrame(ab_records)
ab_df = ab_df.merge(fm[["amfi_code","scheme_name","sub_category"]], on="amfi_code", how="left")
ab_df.to_csv(os.path.join(PROCESSED,"alpha_beta.csv"), index=False)
print("Alpha & Beta computed for", len(ab_df), "funds")
print(ab_df[["scheme_name","beta","alpha_ann","r_squared"]].head(8).to_string(index=False))
print("\nSaved: alpha_beta.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 8 — Compute Maximum Drawdown
# max_dd = min( NAV / running_max - 1 )
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing Maximum Drawdown ──")

dd_records = []
for code in nav_pivot.columns:
    series      = nav_pivot[code].dropna()
    rolling_max = series.cummax()
    drawdown    = (series - rolling_max) / rolling_max
    max_dd      = drawdown.min()
    max_dd_date = drawdown.idxmin()
    dd_records.append({
        "amfi_code"    : code,
        "max_drawdown_pct" : round(max_dd * 100, 2),
        "max_dd_date"  : max_dd_date.date() if pd.notnull(max_dd_date) else None,
    })

dd_df = pd.DataFrame(dd_records)
dd_df = dd_df.merge(fm[["amfi_code","scheme_name"]], on="amfi_code", how="left")
dd_df.to_csv(os.path.join(PROCESSED,"max_drawdown.csv"), index=False)
print("Worst drawdowns:")
print(dd_df.nsmallest(5,"max_drawdown_pct")[["scheme_name","max_drawdown_pct","max_dd_date"]].to_string(index=False))
print("\nSaved: max_drawdown.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 9 — Build Fund Scorecard (Composite Score 0-100)
# Weights: 30% 3yr return + 25% Sharpe + 20% Alpha + 15% Expense + 10% MaxDD
# ═══════════════════════════════════════════════════════════════════
print("\n── Building Fund Scorecard ──")

scorecard = cagr_df[["amfi_code","scheme_name","fund_house","sub_category","cagr_3yr_pct"]].copy()
scorecard = scorecard.merge(sharpe_df[["amfi_code","sharpe_ratio"]], on="amfi_code", how="left")
scorecard = scorecard.merge(ab_df[["amfi_code","alpha_ann","beta"]], on="amfi_code", how="left")
scorecard = scorecard.merge(dd_df[["amfi_code","max_drawdown_pct"]], on="amfi_code", how="left")
scorecard = scorecard.merge(fm[["amfi_code","expense_ratio_pct"]], on="amfi_code", how="left")
scorecard = scorecard.dropna(subset=["sharpe_ratio"])

def rank_score(series, ascending=True):
    """Convert values to 0-100 rank scores."""
    ranked = series.rank(ascending=ascending, pct=True) * 100
    return ranked.round(1)

scorecard["score_return"]   = rank_score(scorecard["cagr_3yr_pct"],     ascending=True)
scorecard["score_sharpe"]   = rank_score(scorecard["sharpe_ratio"],      ascending=True)
scorecard["score_alpha"]    = rank_score(scorecard["alpha_ann"],          ascending=True)
scorecard["score_expense"]  = rank_score(scorecard["expense_ratio_pct"], ascending=False)  # lower is better
scorecard["score_drawdown"] = rank_score(scorecard["max_drawdown_pct"],  ascending=False)  # less negative is better

scorecard["composite_score"] = (
    scorecard["score_return"]   * 0.30 +
    scorecard["score_sharpe"]   * 0.25 +
    scorecard["score_alpha"]    * 0.20 +
    scorecard["score_expense"]  * 0.15 +
    scorecard["score_drawdown"] * 0.10
).round(1)

scorecard = scorecard.sort_values("composite_score", ascending=False).reset_index(drop=True)
scorecard["rank"] = scorecard.index + 1
scorecard.to_csv(os.path.join(PROCESSED,"fund_scorecard.csv"), index=False)

print("\nTOP 10 FUNDS BY COMPOSITE SCORE:")
print(scorecard[["rank","scheme_name","composite_score","cagr_3yr_pct",
                  "sharpe_ratio","alpha_ann"]].head(10).to_string(index=False))
print("\nSaved: fund_scorecard.csv")


# ═══════════════════════════════════════════════════════════════════
# CELL 10 — CHART: Benchmark Comparison (Top 5 funds vs Nifty 100)
# ═══════════════════════════════════════════════════════════════════
print("\n── Plotting Benchmark Comparison ──")

top5_codes = scorecard.head(5)["amfi_code"].tolist()
top5_names = scorecard.head(5)[["amfi_code","scheme_name"]].set_index("amfi_code")["scheme_name"]

# Normalise to 100 at start date
start_date = pd.Timestamp("2022-01-01")
fig, ax    = plt.subplots(figsize=(14,6))

for code in top5_codes:
    series = nav_pivot[code].dropna()
    series = series[series.index >= start_date]
    if len(series) < 2:
        continue
    norm   = series / series.iloc[0] * 100
    label  = " ".join(str(top5_names.get(code,"")).split()[:3])
    ax.plot(norm.index, norm.values, linewidth=1.8, label=label)

# Plot Nifty 100
bm_series = nifty100[bm_col].dropna()
bm_series = bm_series[bm_series.index >= start_date]
if len(bm_series) > 2:
    bm_norm = bm_series / bm_series.iloc[0] * 100
    ax.plot(bm_norm.index, bm_norm.values, linewidth=2.5,
            color="black", linestyle="--", label="Nifty 100 (Benchmark)")

ax.set_title("Top 5 Funds vs Nifty 100 — Indexed to 100 (Jan 2022)", fontsize=14, fontweight="bold")
ax.set_xlabel("Date"); ax.set_ylabel("Indexed Value (Base = 100)")
ax.legend(fontsize=8)
ax.axhline(100, color="grey", linewidth=0.7, linestyle=":")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"16_benchmark_comparison.png"), dpi=150)
plt.close()
print("Chart saved: 16_benchmark_comparison.png")


# ═══════════════════════════════════════════════════════════════════
# CELL 11 — CHART: Scorecard Heatmap
# ═══════════════════════════════════════════════════════════════════
heat_data = scorecard.head(15).set_index("scheme_name")[
    ["score_return","score_sharpe","score_alpha","score_expense","score_drawdown","composite_score"]]
heat_data.index = heat_data.index.str.split(" ").str[:3].str.join(" ")

fig, ax = plt.subplots(figsize=(12,8))
sns.heatmap(heat_data, annot=True, fmt=".0f", cmap="RdYlGn",
            vmin=0, vmax=100, ax=ax, linewidths=0.3,
            cbar_kws={"label":"Score (0-100)"})
ax.set_title("Fund Scorecard Heatmap — Top 15 Funds", fontsize=13, fontweight="bold")
plt.xticks(rotation=30, ha="right"); plt.yticks(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"17_scorecard_heatmap.png"), dpi=150)
plt.close()
print("Chart saved: 17_scorecard_heatmap.png")


# ═══════════════════════════════════════════════════════════════════
# CELL 12 — Summary
# ═══════════════════════════════════════════════════════════════════
print(f"""
╔══════════════════════════════════════════════════════════╗
║         DAY 4 — PERFORMANCE ANALYTICS COMPLETE          ║
╠══════════════════════════════════════════════════════════╣
║  Files saved to data/processed/:                        ║
║    returns_daily.csv     — Daily returns all funds      ║
║    cagr_report.csv       — 1yr/3yr/5yr CAGR             ║
║    sharpe_values.csv     — Sharpe ratios                ║
║    sortino_values.csv    — Sortino ratios               ║
║    alpha_beta.csv        — Alpha & Beta vs Nifty 100    ║
║    max_drawdown.csv      — Worst peak-to-trough loss    ║
║    fund_scorecard.csv    — Composite ranked scorecard   ║
║  Charts saved:                                          ║
║    16_benchmark_comparison.png                          ║
║    17_scorecard_heatmap.png                             ║
╚══════════════════════════════════════════════════════════╝

TOP 3 FUNDS (by composite score):
  #1 : {scorecard.iloc[0]['scheme_name']}
  #2 : {scorecard.iloc[1]['scheme_name']}
  #3 : {scorecard.iloc[2]['scheme_name']}
""")
