-- =============================================================
-- queries.sql
-- Bluestock MF Capstone — 10 Analytical SQL Queries
-- Run these in SQLite CLI or DB Browser for SQLite
-- =============================================================


-- ── Query 1: Top 5 funds by 3-year return ─────────────────
-- Shows which funds gave the highest 3-year CAGR
SELECT
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 5;


-- ── Query 2: Average NAV per month for a fund ─────────────
-- Shows monthly average NAV for HDFC Top 100 (code 125497)
SELECT
    SUBSTR(nav_date, 1, 7)  AS month,
    ROUND(AVG(nav), 2)      AS avg_nav,
    ROUND(MIN(nav), 2)      AS min_nav,
    ROUND(MAX(nav), 2)      AS max_nav
FROM fact_nav
WHERE amfi_code = '125497'
GROUP BY month
ORDER BY month;


-- ── Query 3: SIP inflow year-on-year growth ───────────────
SELECT
    SUBSTR(month, 1, 4)             AS year,
    ROUND(SUM(sip_inflow_crore), 0) AS total_sip_inflow_crore
FROM fact_sip_industry
GROUP BY year
ORDER BY year;


-- ── Query 4: Transaction count and amount by state ────────
SELECT
    state,
    COUNT(*)                        AS num_transactions,
    ROUND(SUM(amount_inr)/1e7, 2)  AS total_amount_crore
FROM fact_transactions
GROUP BY state
ORDER BY total_amount_crore DESC;


-- ── Query 5: Funds with expense ratio below 1% ────────────
SELECT
    scheme_name,
    fund_house,
    sub_category,
    expense_ratio_pct
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;


-- ── Query 6: Top 5 funds by Sharpe ratio ──────────────────
SELECT
    f.scheme_name,
    f.fund_house,
    f.risk_category,
    ROUND(p.sharpe_ratio, 3) AS sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
ORDER BY p.sharpe_ratio DESC
LIMIT 5;


-- ── Query 7: SIP vs Lumpsum vs Redemption split ───────────
SELECT
    transaction_type,
    COUNT(*)                        AS num_transactions,
    ROUND(SUM(amount_inr)/1e7, 2)  AS total_amount_crore,
    ROUND(AVG(amount_inr), 0)      AS avg_amount_inr
FROM fact_transactions
GROUP BY transaction_type;


-- ── Query 8: AUM by fund house (latest period) ────────────
SELECT
    fund_house,
    period,
    ROUND(aum_crore, 0) AS aum_crore
FROM fact_aum
WHERE period = (SELECT MAX(period) FROM fact_aum)
ORDER BY aum_crore DESC;


-- ── Query 9: Investor age group vs average SIP amount ─────
SELECT
    age_group,
    COUNT(DISTINCT investor_id)     AS num_investors,
    ROUND(AVG(amount_inr), 0)      AS avg_sip_amount_inr
FROM fact_transactions
WHERE transaction_type = 'Sip'
GROUP BY age_group
ORDER BY age_group;


-- ── Query 10: Funds with negative alpha (underperformers) ──
SELECT
    f.scheme_name,
    f.fund_house,
    f.sub_category,
    ROUND(p.alpha, 3)           AS alpha,
    ROUND(p.return_3yr_pct, 2) AS return_3yr_pct,
    ROUND(p.sharpe_ratio, 3)   AS sharpe_ratio
FROM fact_performance p
JOIN dim_fund f ON p.amfi_code = f.amfi_code
WHERE p.alpha < 0
ORDER BY p.alpha ASC;
