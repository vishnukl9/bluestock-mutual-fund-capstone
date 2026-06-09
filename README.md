# Bluestock Fintech — Mutual Fund Analytics Platform

> End-to-End Data Engineering · ETL Pipeline · Interactive Dashboard
> Bluestock Fintech Internship Capstone Project · June 2026

---

## Project Overview

This project builds a full-stack **Mutual Fund Analytics Platform** that ingests publicly available data from AMFI India, transforms it through a robust ETL pipeline, stores it in a relational SQLite database, and presents insights via an interactive Power BI dashboard.

**Tech Stack:** Python 3.10 · Pandas · NumPy · SciPy · Matplotlib · Seaborn · SQLite3 · SQLAlchemy · Power BI

---

## Deliverables

| # | Deliverable | File | Status |
|---|---|---|---|
| D1 | ETL Pipeline | `scripts/etl_pipeline.py` | Done |
| D2 | SQLite Database | `data/db/bluestock_mf.db` | Done |
| D3 | EDA Notebook | `notebooks/03_eda_analysis.py` | Done |
| D4 | Performance Metrics | `notebooks/04_performance_analytics.py` | Done |
| D5 | Power BI Dashboard | `dashboard/bluestock_mf_dashboard.pbix` | Done |
| D6 | Advanced Analytics | `notebooks/05_advanced_analytics.py` | Done |
| D7 | Final Report + Slides | `reports/` | Done |

---

## Folder Structure

```
bluestock_mf_capstone/
├── data/
│   ├── raw/           <- Original CSV datasets (10 files)
│   ├── processed/     <- Cleaned CSVs + computed metrics
│   │   └── charts/    <- All 21 exported chart PNGs
│   └── db/            <- bluestock_mf.db (SQLite)
├── notebooks/
│   ├── 03_eda_analysis.py
│   ├── 04_performance_analytics.py
│   └── 05_advanced_analytics.py
├── scripts/
│   ├── etl_pipeline.py       <- Master ETL script
│   ├── clean_nav.py
│   ├── clean_transactions.py
│   ├── clean_all.py
│   └── live_nav_fetch.py
├── sql/
│   ├── schema.sql
│   └── queries.sql
├── dashboard/
│   └── bluestock_mf_dashboard.pbix
├── reports/
│   ├── Final_Report.pdf
│   └── Bluestock_MF_Presentation.pptx
├── data_ingestion.py
└── README.md
```

---

## How to Run

### 1. Install Dependencies
```bash
pip install pandas numpy matplotlib seaborn plotly sqlalchemy requests scipy jupyter
```

### 2. Run the Full ETL Pipeline
```bash
python scripts/etl_pipeline.py
```

### 3. Run EDA Analysis
```bash
python notebooks/03_eda_analysis.py
```

### 4. Run Performance Analytics
```bash
python notebooks/04_performance_analytics.py
```

### 5. Run Advanced Analytics
```bash
python notebooks/05_advanced_analytics.py
```

---

## Key Findings

1. Mid-Cap Funds Outperform — ICICI Pru, HDFC and Axis Mid-Cap rank #1-3 on composite score
2. SIP Culture Deepening — Monthly inflows grew 3x to Rs.31,002 Cr (Dec 2025)
3. Large-Cap Correlation — 0.85-0.95 correlation; multiple large-caps add little diversification
4. At-Risk Investors — 15-20% of active SIP investors show gaps over 35 days between payments
5. Sector Concentration — Financial Services + IT = 35-40% of all equity fund portfolios

---

## Data Sources

- AMFI India: https://www.amfiindia.com
- mfapi.in: https://api.mfapi.in
- NSE India: https://www.nseindia.com

All data is publicly available. This project is for educational purposes only.

---

## Author

Vishnu — Data Analyst Intern, Bluestock Fintech Pvt. Ltd.
June 2026
