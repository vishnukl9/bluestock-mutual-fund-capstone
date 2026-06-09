-- =============================================================
-- schema.sql
-- Bluestock MF Capstone — Star Schema for SQLite
-- =============================================================

-- Drop tables if they already exist (for clean re-runs)
DROP TABLE IF EXISTS fact_sip_industry;
DROP TABLE IF EXISTS fact_aum;
DROP TABLE IF EXISTS fact_portfolio;
DROP TABLE IF EXISTS fact_performance;
DROP TABLE IF EXISTS fact_transactions;
DROP TABLE IF EXISTS fact_nav;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_fund;

-- -------------------------------------------------------------
-- DIMENSION: dim_fund
-- One row per mutual fund scheme (40 schemes)
-- -------------------------------------------------------------
CREATE TABLE dim_fund (
    amfi_code           TEXT    PRIMARY KEY,
    fund_house          TEXT    NOT NULL,
    scheme_name         TEXT    NOT NULL,
    category            TEXT,           -- Equity / Debt / Hybrid
    sub_category        TEXT,           -- Large Cap / Mid Cap etc.
    plan                TEXT,           -- Direct / Regular
    launch_date         DATE,
    benchmark           TEXT,
    expense_ratio_pct   REAL,
    exit_load_pct       REAL,
    fund_manager        TEXT,
    risk_category       TEXT,           -- Low / Moderate / High / Very High
    sebi_category_code  TEXT
);

-- -------------------------------------------------------------
-- DIMENSION: dim_date
-- One row per calendar date (auto-generated in Python)
-- -------------------------------------------------------------
CREATE TABLE dim_date (
    date_id     TEXT    PRIMARY KEY,    -- YYYY-MM-DD string
    year        INTEGER,
    month       INTEGER,
    quarter     INTEGER,
    month_name  TEXT,
    is_weekday  INTEGER                 -- 1 = weekday, 0 = weekend
);

-- -------------------------------------------------------------
-- FACT: fact_nav
-- Daily NAV for each fund (46,000 rows)
-- -------------------------------------------------------------
CREATE TABLE fact_nav (
    amfi_code           TEXT    NOT NULL,
    nav_date            TEXT    NOT NULL,   -- YYYY-MM-DD
    nav                 REAL    NOT NULL,
    daily_return_pct    REAL,               -- computed: nav_t/nav_t-1 - 1
    PRIMARY KEY (amfi_code, nav_date),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- -------------------------------------------------------------
-- FACT: fact_transactions
-- Investor SIP / Lumpsum / Redemption transactions (32,000+ rows)
-- -------------------------------------------------------------
CREATE TABLE fact_transactions (
    tx_id               TEXT    PRIMARY KEY,
    investor_id         TEXT    NOT NULL,
    amfi_code           TEXT    NOT NULL,
    transaction_date    TEXT    NOT NULL,
    transaction_type    TEXT    NOT NULL,   -- SIP / Lumpsum / Redemption
    amount_inr          REAL    NOT NULL,
    state               TEXT,
    city                TEXT,
    city_tier           TEXT,               -- T30 / B30
    age_group           TEXT,
    gender              TEXT,
    annual_income_lakh  REAL,
    payment_mode        TEXT,
    kyc_status          TEXT,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- -------------------------------------------------------------
-- FACT: fact_performance
-- Pre-computed risk/return metrics per scheme (40 rows)
-- -------------------------------------------------------------
CREATE TABLE fact_performance (
    amfi_code           TEXT    PRIMARY KEY,
    return_1yr_pct      REAL,
    return_3yr_pct      REAL,
    return_5yr_pct      REAL,
    benchmark_3yr_pct   REAL,
    alpha               REAL,
    beta                REAL,
    sharpe_ratio        REAL,
    sortino_ratio       REAL,
    std_dev_ann_pct     REAL,
    max_drawdown_pct    REAL,
    morningstar_rating  INTEGER,
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- -------------------------------------------------------------
-- FACT: fact_portfolio
-- Top equity holdings per fund (320 rows)
-- -------------------------------------------------------------
CREATE TABLE fact_portfolio (
    amfi_code       TEXT    NOT NULL,
    stock_symbol    TEXT    NOT NULL,
    stock_name      TEXT,
    weight_pct      REAL,
    sector          TEXT,
    as_of_date      TEXT,
    PRIMARY KEY (amfi_code, stock_symbol),
    FOREIGN KEY (amfi_code) REFERENCES dim_fund(amfi_code)
);

-- -------------------------------------------------------------
-- FACT: fact_aum
-- Quarterly AUM by fund house (90 rows)
-- -------------------------------------------------------------
CREATE TABLE fact_aum (
    fund_house      TEXT    NOT NULL,
    period          TEXT    NOT NULL,   -- e.g. 2024-Q4
    aum_crore       REAL,
    PRIMARY KEY (fund_house, period)
);

-- -------------------------------------------------------------
-- FACT: fact_sip_industry
-- Monthly industry-level SIP data (48 rows)
-- -------------------------------------------------------------
CREATE TABLE fact_sip_industry (
    month                       TEXT    PRIMARY KEY,    -- YYYY-MM
    sip_inflow_crore            REAL,
    active_sip_accounts_crore   REAL,
    new_sip_accounts_lakh       REAL,
    sip_aum_lakh_crore          REAL,
    yoy_growth_pct              REAL
);
