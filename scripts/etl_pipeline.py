"""
etl_pipeline.py
===============
Day 2 — Mutual Fund Analytics Project
Master ETL script:
  1. Runs all cleaning steps
  2. Creates SQLite database from schema.sql
  3. Loads all cleaned CSVs into the database
  4. Verifies row counts

Run with:  python etl_pipeline.py

Author : Bluestock MF Capstone
"""

import os
import sqlite3
import pandas as pd
from sqlalchemy import create_engine, text

# ── Paths ────────────────────────────────────────────────
PROCESSED = os.path.join("data", "processed")
DB_PATH   = os.path.join("data", "db", "bluestock_mf.db")
SCHEMA    = os.path.join("sql", "schema.sql")

SEP = "=" * 65


# ── Step 1: Run cleaning scripts ─────────────────────────
def run_cleaning():
    print(f"\n{SEP}")
    print("  STEP 1 — Running data cleaning scripts")
    print(SEP)
    os.system("python scripts\\clean_nav.py")
    os.system("python scripts\\clean_transactions.py")
    os.system("python scripts\\clean_all.py")


# ── Step 2: Create database from schema ──────────────────
def create_database():
    print(f"\n{SEP}")
    print("  STEP 2 — Creating SQLite database")
    print(SEP)

    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    with open(SCHEMA, "r") as f:
        schema_sql = f.read()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()
    print(f"  ✅ Database created → {DB_PATH}")


# ── Step 3: Load all cleaned data ────────────────────────
def load_data():
    print(f"\n{SEP}")
    print("  STEP 3 — Loading cleaned data into SQLite")
    print(SEP)

    engine = create_engine(f"sqlite:///{DB_PATH}")

    # Helper to load a CSV into a table
    def load(csv_filename, table_name, if_exists="replace"):
        path = os.path.join(PROCESSED, csv_filename)
        if not os.path.exists(path):
            print(f"  ⚠  File not found: {path} — skipping")
            return 0
        df = pd.read_csv(path)
        df.to_sql(table_name, engine, if_exists=if_exists, index=False)
        print(f"  ✅ {table_name:<25} ← {len(df):>8,} rows  ({csv_filename})")
        return len(df)

    total = 0
    total += load("clean_fund_master.csv",        "dim_fund")
    total += load("clean_nav.csv",                "fact_nav")
    total += load("clean_transactions.csv",        "fact_transactions")
    total += load("clean_scheme_performance.csv",  "fact_performance")
    total += load("clean_portfolio_holdings.csv",  "fact_portfolio")
    total += load("clean_aum_by_fund_house.csv",   "fact_aum")
    total += load("clean_monthly_sip_inflows.csv", "fact_sip_industry")

    print(f"\n  Total rows loaded : {total:,}")


# ── Step 4: Verify ───────────────────────────────────────
def verify():
    print(f"\n{SEP}")
    print("  STEP 4 — Verification")
    print(SEP)

    engine = create_engine(f"sqlite:///{DB_PATH}")

    tables = [
        "dim_fund", "fact_nav", "fact_transactions",
        "fact_performance", "fact_portfolio",
        "fact_aum", "fact_sip_industry"
    ]

    with engine.connect() as conn:
        print(f"\n  {'Table':<28} {'Rows':>10}")
        print("  " + "-" * 40)
        all_ok = True
        for table in tables:
            try:
                result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                count  = result.fetchone()[0]
                status = "✅" if count > 0 else "⚠ EMPTY"
                if count == 0:
                    all_ok = False
                print(f"  {table:<28} {count:>10,}  {status}")
            except Exception as e:
                print(f"  {table:<28}  ERROR: {e}")
                all_ok = False

    print(f"\n  {'Database status: PASS ✅' if all_ok else 'Database status: REVIEW ⚠'}")


# ── Main ─────────────────────────────────────────────────
def main():
    print(f"\n{SEP}")
    print("  BLUESTOCK MF CAPSTONE — ETL Pipeline")
    print(SEP)

    run_cleaning()
    create_database()
    load_data()
    verify()

    print(f"\n{SEP}")
    print("  ETL Pipeline complete. Database ready at:")
    print(f"  {DB_PATH}")
    print(SEP + "\n")


if __name__ == "__main__":
    main()
