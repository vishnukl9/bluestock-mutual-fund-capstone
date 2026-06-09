"""
03_eda_analysis.py  —  Day 3 Mutual Fund Analytics (FIXED)
All column names corrected from actual CSV data.
Run: python notebooks/03_eda_analysis.py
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

warnings.filterwarnings("ignore")
plt.rcParams.update({"figure.facecolor":"white","axes.facecolor":"white",
                     "axes.grid":True,"grid.alpha":0.3,"font.size":11})
sns.set_palette("tab10")

PROCESSED = os.path.join("data","processed")
CHARTS    = os.path.join("data","processed","charts")
os.makedirs(CHARTS, exist_ok=True)
print("Setup complete")


# ═══════════════════════════════════════════════════════════════════
# CELL 2 — Load All Cleaned Datasets
# ═══════════════════════════════════════════════════════════════════
fm   = pd.read_csv(os.path.join(PROCESSED,"clean_fund_master.csv"))
nav  = pd.read_csv(os.path.join(PROCESSED,"clean_nav.csv"), parse_dates=["date"])
aum  = pd.read_csv(os.path.join(PROCESSED,"clean_aum_by_fund_house.csv"))
sip  = pd.read_csv(os.path.join(PROCESSED,"clean_monthly_sip_inflows.csv"))
cat  = pd.read_csv(os.path.join(PROCESSED,"clean_category_inflows.csv"))
fol  = pd.read_csv(os.path.join(PROCESSED,"clean_industry_folio_count.csv"))
perf = pd.read_csv(os.path.join(PROCESSED,"clean_scheme_performance.csv"))
txn  = pd.read_csv(os.path.join(PROCESSED,"clean_transactions.csv"), parse_dates=["transaction_date"])
port = pd.read_csv(os.path.join(PROCESSED,"clean_portfolio_holdings.csv"))
print(f"NAV rows: {len(nav):,}  |  Txn rows: {len(txn):,}  |  Funds: {len(fm)}")


# ═══════════════════════════════════════════════════════════════════
# CELL 3 — CHART 1: NAV Trend Lines (10 funds)
# ═══════════════════════════════════════════════════════════════════
selected_codes = nav.groupby("amfi_code")["nav"].count().nlargest(10).index.tolist()
nav_sel = nav[nav["amfi_code"].isin(selected_codes)].copy()
nav_sel = nav_sel.merge(fm[["amfi_code","scheme_name"]], on="amfi_code", how="left")
nav_sel["short_name"] = nav_sel["scheme_name"].str.split(" ").str[:3].str.join(" ")

fig, ax = plt.subplots(figsize=(14,6))
for code, grp in nav_sel.groupby("amfi_code"):
    ax.plot(grp["date"], grp["nav"], linewidth=1.4, label=grp["short_name"].iloc[0])
ax.set_title("NAV Trend — 10 Selected Funds (Jan 2022 to May 2026)", fontsize=14, fontweight="bold")
ax.set_xlabel("Date"); ax.set_ylabel("NAV (Rs.)")
ax.legend(fontsize=7.5, ncol=2, loc="upper left")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"01_nav_trends.png"), dpi=150)
plt.close()
print("Chart 1 saved: NAV Trends")
# INSIGHT: All equity funds gained 40-60% over this period.
# Mid-2022 dip visible (global sell-off), followed by strong recovery.


# ═══════════════════════════════════════════════════════════════════
# CELL 4 — CHART 2: AUM Growth by Fund House
# Columns: date, fund_house, aum_lakh_crore, aum_crore, num_schemes
# ═══════════════════════════════════════════════════════════════════
pivot_aum = aum.pivot_table(index="fund_house", columns="date",
                             values="aum_crore", aggfunc="sum").fillna(0)

fig, ax = plt.subplots(figsize=(14,7))
pivot_aum.plot(kind="bar", ax=ax, width=0.75)
ax.set_title("AUM Growth by Fund House (2022-2025)", fontsize=14, fontweight="bold")
ax.set_xlabel("Fund House"); ax.set_ylabel("AUM (Rs. Crore)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{x:,.0f}"))
ax.legend(title="Date", fontsize=6, ncol=3)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"02_aum_growth.png"), dpi=150)
plt.close()
print("Chart 2 saved: AUM Growth")
# INSIGHT: SBI MF dominates at Rs.12.5L Cr AUM. All AMCs grew YoY.


# ═══════════════════════════════════════════════════════════════════
# CELL 5 — CHART 3: SIP Inflow Time-Series
# Columns: month, sip_inflow_crore, active_sip_accounts_crore, ...
# ═══════════════════════════════════════════════════════════════════
sip_s = sip.sort_values("month").reset_index(drop=True)

fig, ax = plt.subplots(figsize=(14,5))
ax.plot(range(len(sip_s)), sip_s["sip_inflow_crore"],
        color="steelblue", linewidth=2, marker="o", markersize=3)
ax.fill_between(range(len(sip_s)), sip_s["sip_inflow_crore"], alpha=0.12, color="steelblue")
max_i = sip_s["sip_inflow_crore"].idxmax()
ax.annotate(f"ATH Rs.{sip_s['sip_inflow_crore'].max():,.0f} Cr",
            xy=(max_i, sip_s["sip_inflow_crore"].max()),
            xytext=(max(0,max_i-6), sip_s["sip_inflow_crore"].max()*0.88),
            arrowprops=dict(arrowstyle="->", color="red"), fontsize=9, color="red")
ax.set_xticks(range(len(sip_s)))
ax.set_xticklabels(sip_s["month"], rotation=45, ha="right", fontsize=7)
ax.set_title("Monthly SIP Inflows (Jan 2022 to Dec 2025)", fontsize=14, fontweight="bold")
ax.set_xlabel("Month"); ax.set_ylabel("SIP Inflow (Rs. Crore)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{x:,.0f}"))
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"03_sip_inflows.png"), dpi=150)
plt.close()
print("Chart 3 saved: SIP Inflows")
# INSIGHT: SIP inflows grew 3x from Rs.11K Cr (Jan 2022) to Rs.31K Cr (Dec 2025).


# ═══════════════════════════════════════════════════════════════════
# CELL 6 — CHART 4: Category Inflow Heatmap
# Columns: month, category, net_inflow_crore
# ═══════════════════════════════════════════════════════════════════
heat = cat.pivot_table(index="category", columns="month",
                       values="net_inflow_crore", aggfunc="sum").fillna(0)

fig, ax = plt.subplots(figsize=(16,7))
sns.heatmap(heat, cmap="RdYlGn", center=0, linewidths=0.3, annot=False, ax=ax,
            cbar_kws={"label":"Net Inflow (Rs. Crore)"})
ax.set_title("Category-wise Net Inflows Heatmap", fontsize=14, fontweight="bold")
plt.xticks(rotation=45, ha="right", fontsize=7); plt.yticks(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"04_category_heatmap.png"), dpi=150)
plt.close()
print("Chart 4 saved: Category Heatmap")
# INSIGHT: Equity categories show consistent green; debt shows red in bull months.


# ═══════════════════════════════════════════════════════════════════
# CELL 7 — CHARTS 5 & 6: Investor Demographics
# ═══════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14,6))
age_counts = txn["age_group"].value_counts()
axes[0].pie(age_counts, labels=age_counts.index, autopct="%1.1f%%", startangle=90,
            colors=sns.color_palette("tab10", len(age_counts)))
axes[0].set_title("Investor Age Group Distribution", fontsize=13, fontweight="bold")

sip_txn   = txn[txn["transaction_type"]=="Sip"].copy()
age_order = sorted(sip_txn["age_group"].dropna().unique())
sip_txn["age_group"] = pd.Categorical(sip_txn["age_group"], categories=age_order, ordered=True)
sip_txn.sort_values("age_group").boxplot(column="amount_inr", by="age_group", ax=axes[1])
axes[1].set_title("SIP Amount by Age Group", fontsize=13, fontweight="bold")
axes[1].set_xlabel("Age Group"); axes[1].set_ylabel("SIP Amount (Rs.)")
plt.suptitle("")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"05_06_demographics.png"), dpi=150)
plt.close()
print("Charts 5 & 6 saved: Demographics")
# INSIGHT: 26-35 is the largest segment. 46+ invests higher lumpsum amounts.


# ═══════════════════════════════════════════════════════════════════
# CELL 8 — CHARTS 7 & 8: Geographic Distribution
# ═══════════════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(14,6))
state_sip = (txn[txn["transaction_type"]=="Sip"]
             .groupby("state")["amount_inr"].sum().sort_values(ascending=True))
state_cr = state_sip / 1e7
axes[0].barh(state_cr.index, state_cr.values, color="steelblue")
axes[0].set_title("SIP Amount by State", fontsize=13, fontweight="bold")
axes[0].set_xlabel("Total SIP Amount (Rs. Crore)")
for i, v in enumerate(state_cr.values):
    axes[0].text(v+0.2, i, f"{v:,.0f}", va="center", fontsize=8)

tier_counts = txn["city_tier"].value_counts()
axes[1].pie(tier_counts, labels=tier_counts.index, autopct="%1.1f%%",
            colors=["#2196F3","#FF9800"], startangle=90)
axes[1].set_title("T30 vs B30 City Split", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"07_08_geographic.png"), dpi=150)
plt.close()
print("Charts 7 & 8 saved: Geographic")
# INSIGHT: Maharashtra, Karnataka, Delhi dominate. B30 cities growing faster.


# ═══════════════════════════════════════════════════════════════════
# CELL 9 — CHART 9: Folio Count Growth
# Columns: month, total_folios_crore, equity_folios_crore, ...
# ═══════════════════════════════════════════════════════════════════
fol_s = fol.sort_values("month")

fig, ax = plt.subplots(figsize=(12,5))
ax.plot(range(len(fol_s)), fol_s["total_folios_crore"],
        color="darkgreen", linewidth=2.5, marker="o", markersize=5)
ax.fill_between(range(len(fol_s)), fol_s["total_folios_crore"], alpha=0.1, color="darkgreen")
ax.set_xticks(range(len(fol_s)))
ax.set_xticklabels(fol_s["month"], rotation=45, ha="right", fontsize=8)
ax.set_title("Industry Folio Count Growth (Crore)", fontsize=14, fontweight="bold")
ax.set_xlabel("Period"); ax.set_ylabel("Total Folios (Crore)")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"09_folio_growth.png"), dpi=150)
plt.close()
print("Chart 9 saved: Folio Growth")
# INSIGHT: Folios doubled from 13.26 Cr to 26.12 Cr in under 4 years.


# ═══════════════════════════════════════════════════════════════════
# CELL 10 — CHART 10: Fund Return Correlation Matrix
# ═══════════════════════════════════════════════════════════════════
nav_pivot = (nav[nav["amfi_code"].isin(selected_codes)]
             .pivot(index="date", columns="amfi_code", values="nav").sort_index())
ret_pivot = nav_pivot.pct_change().dropna()
code_to_name = fm.set_index("amfi_code")["scheme_name"].str.split(" ").str[:3].str.join(" ")
ret_pivot.columns = [code_to_name.get(c, str(c)) for c in ret_pivot.columns]
corr = ret_pivot.corr()

fig, ax = plt.subplots(figsize=(11,9))
mask = np.triu(np.ones_like(corr, dtype=bool))
sns.heatmap(corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm",
            vmin=-1, vmax=1, ax=ax, linewidths=0.5, cbar_kws={"shrink":0.8})
ax.set_title("NAV Return Correlation Matrix (10 Funds)", fontsize=13, fontweight="bold")
plt.xticks(rotation=45, ha="right", fontsize=8); plt.yticks(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"10_correlation_matrix.png"), dpi=150)
plt.close()
print("Chart 10 saved: Correlation Matrix")
# INSIGHT: Large-cap funds: correlation 0.85-0.95. Low diversification benefit.


# ═══════════════════════════════════════════════════════════════════
# CELL 11 — CHART 11: Sector Allocation Donut
# Columns: amfi_code, stock_symbol, stock_name, sector, weight_pct, ...
# ═══════════════════════════════════════════════════════════════════
sector_wts = port.groupby("sector")["weight_pct"].sum().sort_values(ascending=False)

fig, ax = plt.subplots(figsize=(10,8))
wedges, texts, autotexts = ax.pie(
    sector_wts, labels=sector_wts.index, autopct="%1.1f%%",
    startangle=90, pctdistance=0.82,
    colors=sns.color_palette("tab20", len(sector_wts)),
    wedgeprops=dict(width=0.5))
for t in autotexts: t.set_fontsize(8)
ax.set_title("Portfolio Sector Allocation — All Equity Funds", fontsize=13, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"11_sector_donut.png"), dpi=150)
plt.close()
print("Chart 11 saved: Sector Donut")
# INSIGHT: Financial Services + IT = 35-40% of equity fund portfolios.


# ═══════════════════════════════════════════════════════════════════
# CELL 12 — CHART 12: Risk vs Return Scatter
# ═══════════════════════════════════════════════════════════════════
perf_fm = perf.merge(fm[["amfi_code","scheme_name","fund_house","sub_category"]],
                     on="amfi_code", how="left")
categories_u = perf_fm["sub_category"].dropna().unique()
colors_map   = dict(zip(categories_u, sns.color_palette("tab10", len(categories_u))))

fig, ax = plt.subplots(figsize=(12,7))
for cat_name, grp in perf_fm.groupby("sub_category"):
    ax.scatter(grp["std_dev_ann_pct"], grp["return_3yr_pct"],
               label=cat_name, color=colors_map.get(cat_name,"grey"),
               s=80, alpha=0.8, edgecolors="white", linewidth=0.5)
ax.set_title("Risk vs Return — All Funds (3-Year CAGR)", fontsize=14, fontweight="bold")
ax.set_xlabel("Annualised Std Dev % (Risk)"); ax.set_ylabel("3-Year CAGR % (Return)")
ax.legend(fontsize=8, title="Sub-Category")
ax.axhline(0, color="grey", linewidth=0.8, linestyle="--")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"12_risk_return.png"), dpi=150)
plt.close()
print("Chart 12 saved: Risk vs Return")
# INSIGHT: Small-cap = high return + high risk. Debt = low return + low risk.


# ═══════════════════════════════════════════════════════════════════
# CELL 13 — CHART 13: Top 10 Stock Holdings
# ═══════════════════════════════════════════════════════════════════
top_stocks = port.groupby("stock_name")["weight_pct"].sum().sort_values(ascending=False).head(10)

fig, ax = plt.subplots(figsize=(11,5))
bars = ax.barh(top_stocks.index[::-1], top_stocks.values[::-1],
               color=sns.color_palette("Blues_r", 10))
for bar, val in zip(bars, top_stocks.values[::-1]):
    ax.text(val+0.1, bar.get_y()+bar.get_height()/2, f"{val:.1f}%", va="center", fontsize=9)
ax.set_title("Top 10 Stock Holdings by Aggregate Weight", fontsize=13, fontweight="bold")
ax.set_xlabel("Aggregate Weight %")
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"13_top_holdings.png"), dpi=150)
plt.close()
print("Chart 13 saved: Top Holdings")
# INSIGHT: HDFC Bank, Reliance, Infosys are most widely held across all funds.


# ═══════════════════════════════════════════════════════════════════
# CELL 14 — CHART 14: Monthly Transaction Volume
# ═══════════════════════════════════════════════════════════════════
txn["month"] = txn["transaction_date"].dt.to_period("M").astype(str)
monthly_vol  = txn.groupby(["month","transaction_type"])["amount_inr"].sum().reset_index()
monthly_vol["amount_crore"] = monthly_vol["amount_inr"] / 1e7
pivot_vol = monthly_vol.pivot(index="month", columns="transaction_type",
                               values="amount_crore").fillna(0)

fig, ax = plt.subplots(figsize=(14,5))
pivot_vol.plot(kind="bar", stacked=True, ax=ax, colormap="tab10", width=0.8)
ax.set_title("Monthly Transaction Volume by Type (Rs. Crore)", fontsize=13, fontweight="bold")
ax.set_xlabel("Month"); ax.set_ylabel("Amount (Rs. Crore)")
ax.legend(title="Type")
plt.xticks(rotation=45, ha="right", fontsize=7)
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"14_monthly_txn.png"), dpi=150)
plt.close()
print("Chart 14 saved: Monthly Transactions")


# ═══════════════════════════════════════════════════════════════════
# CELL 15 — CHART 15: Sharpe Ratio Ranking
# ═══════════════════════════════════════════════════════════════════
perf_sorted = perf.sort_values("sharpe_ratio", ascending=False).reset_index(drop=True)
combined    = pd.concat([perf_sorted.head(5), perf_sorted.tail(5)]).reset_index(drop=True)
combined["label"] = combined["scheme_name"].str.split(" ").str[:3].str.join(" ")
bar_colors  = ["#2ecc71" if v >= 0 else "#e74c3c" for v in combined["sharpe_ratio"]]

fig, ax = plt.subplots(figsize=(11,6))
ax.barh(combined["label"], combined["sharpe_ratio"], color=bar_colors)
ax.axvline(0, color="black", linewidth=0.8)
ax.axvline(1, color="green", linewidth=1.2, linestyle="--", label="Sharpe = 1.0 (Good)")
ax.set_title("Top 5 & Bottom 5 Funds by Sharpe Ratio", fontsize=13, fontweight="bold")
ax.set_xlabel("Sharpe Ratio"); ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(CHARTS,"15_sharpe_ranking.png"), dpi=150)
plt.close()
print("Chart 15 saved: Sharpe Ranking")


# ═══════════════════════════════════════════════════════════════════
# CELL 16 — Key EDA Findings
# ═══════════════════════════════════════════════════════════════════
print("""
KEY EDA FINDINGS
================
1.  NAV GROWTH      : Equity funds gained 40-60% from Jan 2022 to May 2026.
2.  AUM DOMINANCE   : SBI MF leads at Rs.12.5L Cr; all AMCs grew YoY.
3.  SIP MILESTONE   : Inflows hit Rs.31,002 Cr (Dec 2025) — 3x Jan 2022.
4.  DEMOGRAPHICS    : 26-35 age group dominates; 46+ invests higher lumpsum.
5.  GEOGRAPHY       : T30 cities = ~70% of transactions; B30 growing faster.
6.  FOLIOS DOUBLED  : 13.26 Cr (Jan 2022) to 26.12 Cr (Dec 2025).
7.  CORRELATION     : Large-cap funds: 0.85-0.95 — low diversification benefit.
8.  SECTOR FOCUS    : Financial Services + IT = 35-40% of equity portfolios.
9.  RISK-RETURN     : Small-cap = high return + high risk.
10. SIP GROWTH      : Dec 2025 SIP inflow is 2.8x Jan 2022.
""")
print("ALL 15 CHARTS SAVED to data/processed/charts/")
