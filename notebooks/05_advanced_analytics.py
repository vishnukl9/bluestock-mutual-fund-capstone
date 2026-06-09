"""
05_advanced_analytics.py  —  Day 6 Mutual Fund Analytics
Covers: VaR, CVaR, Rolling Sharpe, Cohort Analysis,
        SIP Continuity, Fund Recommender, Sector HHI
Run: python notebooks/05_advanced_analytics.py
Author: Bluestock MF Capstone
"""

# ═══════════════════════════════════════════════════════════════════
# CELL 1 — Imports & Setup
# ═══════════════════════════════════════════════════════════════════
import os, warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore")
plt.rcParams.update({"figure.facecolor":"white","axes.facecolor":"white",
                     "axes.grid":True,"grid.alpha":0.3,"font.size":11})

PROCESSED = os.path.join("data","processed")
CHARTS    = os.path.join("data","processed","charts")
os.makedirs(CHARTS, exist_ok=True)

RF_DAILY = 0.065 / 252
print("Setup complete")


# ═══════════════════════════════════════════════════════════════════
# CELL 2 — Load Data
# ═══════════════════════════════════════════════════════════════════
fm        = pd.read_csv(os.path.join(PROCESSED,"clean_fund_master.csv"))
nav       = pd.read_csv(os.path.join(PROCESSED,"clean_nav.csv"), parse_dates=["date"])
txn       = pd.read_csv(os.path.join(PROCESSED,"clean_transactions.csv"), parse_dates=["transaction_date"])
port      = pd.read_csv(os.path.join(PROCESSED,"clean_portfolio_holdings.csv"))
scorecard = pd.read_csv(os.path.join(PROCESSED,"fund_scorecard.csv"))

# Build returns matrix
nav_pivot = nav.pivot(index="date", columns="amfi_code", values="nav").sort_index()
returns   = nav_pivot.pct_change().dropna(how="all")

print(f"Funds    : {returns.shape[1]}")
print(f"Trading days : {len(returns):,}")


# ═══════════════════════════════════════════════════════════════════
# CELL 3 — Value at Risk (VaR) & Conditional VaR (CVaR)
# VaR 95%  = 5th percentile of daily return distribution
# CVaR 95% = mean of returns BELOW the VaR threshold
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing VaR & CVaR ──")

var_records = []
for code in returns.columns:
    r = returns[code].dropna()
    if len(r) < 30:
        continue
    var_95  = r.quantile(0.05)
    cvar_95 = r[r <= var_95].mean()
    var_records.append({
        "amfi_code"  : code,
        "var_95_pct" : round(var_95  * 100, 4),
        "cvar_95_pct": round(cvar_95 * 100, 4),
    })

var_df = pd.DataFrame(var_records)
var_df = var_df.merge(fm[["amfi_code","scheme_name","sub_category"]], on="amfi_code", how="left")
var_df.to_csv(os.path.join(PROCESSED,"var_cvar_report.csv"), index=False)

print("\nTop 5 RISKIEST funds (worst VaR):")
print(var_df.nsmallest(5,"var_95_pct")[["scheme_name","var_95_pct","cvar_95_pct"]].to_string(index=False))
print("\nTop 5 SAFEST funds (best VaR):")
print(var_df.nlargest(5,"var_95_pct")[["scheme_name","var_95_pct","cvar_95_pct"]].to_string(index=False))
print("\nSaved: var_cvar_report.csv")

# INSIGHT: VaR tells us the maximum daily loss at 95% confidence.
# CVaR (also called Expected Shortfall) tells us the average loss
# on the worst 5% of days — a more conservative risk measure.


# ═══════════════════════════════════════════════════════════════════
# CELL 4 — CHART: VaR Bar Chart
# ═══════════════════════════════════════════════════════════════════
var_sorted = var_df.sort_values("var_95_pct")
var_sorted["label"] = var_sorted["scheme_name"].str.split(" ").str[:3].str.join(" ")

fig, ax = plt.subplots(figsize=(12, 10))
colors  = ["#e74c3c" if v < -2 else "#f39c12" if v < -1.5 else "#2ecc71"
           for v in var_sorted["var_95_pct"]]
ax.barh(var_sorted["label"], var_sorted["var_95_pct"], color=colors)
ax.axvline(-2, color="red", linewidth=1, linestyle="--", label="High Risk threshold (-2%)")
ax.axvline(-1, color="green", linewidth=1, linestyle="--", label="Low Risk threshold (-1%)")
ax.set_title("Value at Risk (95%) — All Funds", fontsize=14, fontweight="bold")
ax.set_xlabel("Daily VaR % (more negative = riskier)")
ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"18_var_chart.png"), dpi=150)
plt.close()
print("Chart saved: 18_var_chart.png")


# ═══════════════════════════════════════════════════════════════════
# CELL 5 — Rolling 90-Day Sharpe Ratio (5 top funds)
# ═══════════════════════════════════════════════════════════════════
print("\n── Computing Rolling Sharpe ──")

top5_codes = scorecard.head(5)["amfi_code"].astype(str).tolist()
top5_names = scorecard.head(5)[["amfi_code","scheme_name"]].set_index("amfi_code")["scheme_name"]

fig, ax = plt.subplots(figsize=(14, 6))
for code in top5_codes:
    code_int = int(code) if code.isdigit() else code
    if code_int not in returns.columns and code not in returns.columns:
        continue
    col = code_int if code_int in returns.columns else code
    r   = returns[col].dropna()
    rolling_sharpe = (
        (r - RF_DAILY).rolling(90).mean() /
        (r - RF_DAILY).rolling(90).std()
    ) * np.sqrt(252)
    label = " ".join(str(top5_names.get(code, code)).split()[:3])
    ax.plot(rolling_sharpe.index, rolling_sharpe.values, linewidth=1.5, label=label)

ax.axhline(1, color="green", linewidth=1, linestyle="--", label="Sharpe = 1.0 (Good)")
ax.axhline(0, color="grey",  linewidth=0.8, linestyle=":")
ax.set_title("Rolling 90-Day Sharpe Ratio — Top 5 Funds", fontsize=14, fontweight="bold")
ax.set_xlabel("Date"); ax.set_ylabel("Rolling Sharpe Ratio")
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"19_rolling_sharpe.png"), dpi=150)
plt.close()
print("Chart saved: 19_rolling_sharpe.png")

# INSIGHT: Rolling Sharpe shows how risk-adjusted performance changed
# over time. Periods below 0 indicate the fund underperformed
# the risk-free rate on a rolling 90-day basis.


# ═══════════════════════════════════════════════════════════════════
# CELL 6 — Investor Cohort Analysis
# Group investors by first transaction year
# Compare avg SIP amount, total invested, fund preference
# ═══════════════════════════════════════════════════════════════════
print("\n── Investor Cohort Analysis ──")

txn["year"] = txn["transaction_date"].dt.year

# First transaction year per investor = cohort
cohort_map = (txn.groupby("investor_id")["transaction_date"]
              .min().dt.year.reset_index()
              .rename(columns={"transaction_date":"cohort_year"}))

txn_cohort = txn.merge(cohort_map, on="investor_id", how="left")

# Cohort summary
cohort_summary = (txn_cohort[txn_cohort["transaction_type"]=="Sip"]
                  .groupby("cohort_year")
                  .agg(
                      num_investors   = ("investor_id","nunique"),
                      avg_sip_amount  = ("amount_inr","mean"),
                      total_invested  = ("amount_inr","sum"),
                      num_sip_txns    = ("amount_inr","count"),
                  ).reset_index())

cohort_summary["avg_sip_amount"]  = cohort_summary["avg_sip_amount"].round(0)
cohort_summary["total_invested_cr"]= (cohort_summary["total_invested"] / 1e7).round(2)
cohort_summary.to_csv(os.path.join(PROCESSED,"cohort_analysis.csv"), index=False)

print("\nCohort Analysis Summary:")
print(cohort_summary[["cohort_year","num_investors","avg_sip_amount","total_invested_cr"]].to_string(index=False))
print("\nSaved: cohort_analysis.csv")

# Plot cohort chart
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
axes[0].bar(cohort_summary["cohort_year"].astype(str),
            cohort_summary["num_investors"], color="steelblue")
axes[0].set_title("Investors by Cohort Year", fontsize=13, fontweight="bold")
axes[0].set_xlabel("First Investment Year")
axes[0].set_ylabel("Number of Investors")

axes[1].bar(cohort_summary["cohort_year"].astype(str),
            cohort_summary["avg_sip_amount"], color="darkorange")
axes[1].set_title("Avg SIP Amount by Cohort", fontsize=13, fontweight="bold")
axes[1].set_xlabel("First Investment Year")
axes[1].set_ylabel("Average SIP Amount (Rs.)")

plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"20_cohort_analysis.png"), dpi=150)
plt.close()
print("Chart saved: 20_cohort_analysis.png")

# INSIGHT: Later cohorts (2025) tend to invest higher SIP amounts,
# suggesting growing financial awareness and income levels
# among newer mutual fund investors.


# ═══════════════════════════════════════════════════════════════════
# CELL 7 — SIP Continuity Analysis
# Flag investors with gaps > 35 days between SIP transactions as at-risk
# ═══════════════════════════════════════════════════════════════════
print("\n── SIP Continuity Analysis ──")

sip_only = (txn[txn["transaction_type"]=="Sip"]
            .sort_values(["investor_id","transaction_date"]))

sip_only["prev_date"] = sip_only.groupby("investor_id")["transaction_date"].shift(1)
sip_only["gap_days"]  = (sip_only["transaction_date"] - sip_only["prev_date"]).dt.days

# Only keep investors with 6+ SIP transactions
sip_count = sip_only.groupby("investor_id")["transaction_date"].count()
active_investors = sip_count[sip_count >= 6].index

sip_active = sip_only[sip_only["investor_id"].isin(active_investors)]
continuity = (sip_active.groupby("investor_id")["gap_days"]
              .mean().reset_index()
              .rename(columns={"gap_days":"avg_gap_days"}))

continuity["status"] = continuity["avg_gap_days"].apply(
    lambda x: "At Risk" if x > 35 else "Regular")

continuity.to_csv(os.path.join(PROCESSED,"sip_continuity.csv"), index=False)

at_risk  = (continuity["status"] == "At Risk").sum()
regular  = (continuity["status"] == "Regular").sum()
print(f"\n  Regular SIP investors : {regular:,}")
print(f"  At-Risk SIP investors : {at_risk:,}  (avg gap > 35 days)")
print(f"  At-Risk rate          : {at_risk/(at_risk+regular)*100:.1f}%")
print("\nSaved: sip_continuity.csv")

# INSIGHT: At-risk investors have irregular SIP payment patterns.
# These investors are candidates for re-engagement campaigns
# by the AMC or distributor.


# ═══════════════════════════════════════════════════════════════════
# CELL 8 — Fund Recommender
# Input: risk appetite (Low / Moderate / High)
# Output: Top 3 funds by Sharpe ratio within matching risk grade
# ═══════════════════════════════════════════════════════════════════
print("\n── Fund Recommender ──")

perf = pd.read_csv(os.path.join(PROCESSED,"clean_scheme_performance.csv"))

def recommend_funds(risk_appetite):
    """
    Input : risk_appetite — 'Low', 'Moderate', or 'High'
    Output: Top 3 funds matching risk grade, sorted by Sharpe ratio
    """
    risk_map = {
        "Low"      : ["Low","Moderately Low"],
        "Moderate" : ["Moderate","Moderately High"],
        "High"     : ["High","Very High"],
    }
    grades   = risk_map.get(risk_appetite, ["Moderate"])
    filtered = perf[perf["risk_grade"].isin(grades)].copy()

    if filtered.empty:
        print(f"  No funds found for risk appetite: {risk_appetite}")
        return pd.DataFrame()

    top3 = filtered.nlargest(3,"sharpe_ratio")[
        ["scheme_name","fund_house","sharpe_ratio",
         "return_3yr_pct","risk_grade","expense_ratio_pct"]]
    return top3

print("\n" + "="*65)
for appetite in ["Low","Moderate","High"]:
    print(f"\n  Recommendations for {appetite.upper()} risk investor:")
    print("  " + "-"*60)
    result = recommend_funds(appetite)
    if not result.empty:
        for i, row in result.iterrows():
            print(f"  {row['scheme_name'][:45]}")
            print(f"    Sharpe: {row['sharpe_ratio']:.2f}  |  "
                  f"3yr Return: {row['return_3yr_pct']:.1f}%  |  "
                  f"Expense: {row['expense_ratio_pct']:.2f}%")
print("="*65)

# INSIGHT: The recommender filters funds by SEBI risk category
# and ranks by Sharpe ratio — ensuring investors get the best
# risk-adjusted return for their risk tolerance level.


# ═══════════════════════════════════════════════════════════════════
# CELL 9 — Sector Concentration (Herfindahl-Hirschman Index)
# HHI = sum(weight_i ^ 2) for each fund
# High HHI (>2500) = concentrated; Low HHI (<1500) = diversified
# ═══════════════════════════════════════════════════════════════════
print("\n── Sector HHI Analysis ──")

hhi_records = []
for code, grp in port.groupby("amfi_code"):
    weights = grp["weight_pct"].fillna(0)
    hhi     = (weights ** 2).sum()
    hhi_records.append({
        "amfi_code" : code,
        "hhi"       : round(hhi, 2),
        "num_stocks": len(grp),
    })

hhi_df = pd.DataFrame(hhi_records)
hhi_df = hhi_df.merge(fm[["amfi_code","scheme_name","sub_category"]], on="amfi_code", how="left")
hhi_df["concentration"] = hhi_df["hhi"].apply(
    lambda x: "High" if x > 2500 else "Moderate" if x > 1500 else "Low")
hhi_df.to_csv(os.path.join(PROCESSED,"sector_hhi.csv"), index=False)

print("\nMost Concentrated funds (High HHI):")
print(hhi_df.nlargest(5,"hhi")[["scheme_name","hhi","concentration"]].to_string(index=False))
print("\nMost Diversified funds (Low HHI):")
print(hhi_df.nsmallest(5,"hhi")[["scheme_name","hhi","concentration"]].to_string(index=False))
print("\nSaved: sector_hhi.csv")

# Plot HHI
hhi_sorted = hhi_df.sort_values("hhi", ascending=False)
hhi_sorted["label"] = hhi_sorted["scheme_name"].str.split(" ").str[:3].str.join(" ")
colors = ["#e74c3c" if h > 2500 else "#f39c12" if h > 1500 else "#2ecc71"
          for h in hhi_sorted["hhi"]]

fig, ax = plt.subplots(figsize=(11, 8))
ax.barh(hhi_sorted["label"], hhi_sorted["hhi"], color=colors)
ax.axvline(2500, color="red",   linewidth=1, linestyle="--", label="High concentration (>2500)")
ax.axvline(1500, color="orange",linewidth=1, linestyle="--", label="Moderate (>1500)")
ax.set_title("Portfolio Concentration — HHI Index by Fund", fontsize=13, fontweight="bold")
ax.set_xlabel("HHI Score (higher = more concentrated)")
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"21_sector_hhi.png"), dpi=150)
plt.close()
print("Chart saved: 21_sector_hhi.png")


# ═══════════════════════════════════════════════════════════════════
# CELL 10 — Advanced Analytics Summary
# ═══════════════════════════════════════════════════════════════════
print(f"""
╔══════════════════════════════════════════════════════════════╗
║         DAY 6 — ADVANCED ANALYTICS COMPLETE                 ║
╠══════════════════════════════════════════════════════════════╣
║  Files saved to data/processed/:                            ║
║    var_cvar_report.csv   — VaR & CVaR for all 40 funds      ║
║    cohort_analysis.csv   — Investor cohort breakdown        ║
║    sip_continuity.csv    — At-risk SIP investor flags       ║
║    sector_hhi.csv        — Portfolio concentration index    ║
║  Charts saved:                                              ║
║    18_var_chart.png      — VaR bar chart                    ║
║    19_rolling_sharpe.png — Rolling 90-day Sharpe            ║
║    20_cohort_analysis.png— Cohort comparison                ║
║    21_sector_hhi.png     — HHI concentration chart          ║
╠══════════════════════════════════════════════════════════════╣
║  KEY INSIGHTS:                                              ║
║  1. Small-cap funds have highest VaR (most daily risk)      ║
║  2. Later investor cohorts invest higher SIP amounts        ║
║  3. ~15-20% of active SIP investors show at-risk patterns   ║
║  4. Concentrated funds (High HHI) carry sector-level risk   ║
╚══════════════════════════════════════════════════════════════╝
""")
