import pandas as pd, os

files = {
    "aum"      : "data/processed/clean_aum_by_fund_house.csv",
    "sip"      : "data/processed/clean_monthly_sip_inflows.csv",
    "category" : "data/processed/clean_category_inflows.csv",
    "folio"    : "data/processed/clean_industry_folio_count.csv",
    "portfolio": "data/processed/clean_portfolio_holdings.csv",
}

for name, path in files.items():
    df = pd.read_csv(path)
    print(f"\n{name}: {list(df.columns)}")