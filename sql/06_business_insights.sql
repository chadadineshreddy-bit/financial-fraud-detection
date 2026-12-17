/*
 * 06_business_insights.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Purpose:
 *   Executive reporting views and business summary queries supporting
 *   stakeholder insights, SQL-to-CSV exports, and Power BI dashboards.
 */

USE financial_fraud_db;

-- 1. Executive Fraud & Alert Effectiveness View
CREATE OR REPLACE VIEW vw_executive_fraud_summary AS
SELECT
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount), 2) AS total_transaction_value,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS total_fraud_transactions,
    ROUND(SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS total_fraud_exposure,
    ROUND(
        SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END) * 100.0 / NULLIF(SUM(amount), 0),
        4
    ) AS fraud_exposure_share_pct,
    SUM(CASE WHEN isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS total_flagged_transactions,
    SUM(CASE WHEN isFlaggedFraud = 1 AND isFraud = 1 THEN 1 ELSE 0 END) AS true_flagged_fraud_count,
    SUM(CASE WHEN isFlaggedFraud = 0 AND isFraud = 1 THEN 1 ELSE 0 END) AS unflagged_fraud_count,
    ROUND(SUM(CASE WHEN isFlaggedFraud = 0 AND isFraud = 1 THEN amount ELSE 0 END), 2) AS unflagged_fraud_exposure
FROM transactions;

-- 2. Channel Risk & Financial Exposure View
CREATE OR REPLACE VIEW vw_channel_risk_summary AS
SELECT
    t.type,
    ta.transaction_category,
    COUNT(*) AS transaction_count,
    ROUND(SUM(t.amount), 2) AS total_transaction_value,
    ROUND(AVG(t.amount), 2) AS avg_transaction_value,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value,
    SUM(CASE WHEN t.isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS flagged_count
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id
GROUP BY t.type, ta.transaction_category;

-- 3. Daily Simulation Trend View
CREATE OR REPLACE VIEW vw_daily_fraud_trends AS
SELECT
    ta.transaction_day,
    COUNT(*) AS total_transactions,
    ROUND(SUM(t.amount), 2) AS total_value,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id
GROUP BY ta.transaction_day;

-- Query Executive Views
SELECT * FROM vw_executive_fraud_summary;
SELECT * FROM vw_channel_risk_summary ORDER BY fraud_exposure_value DESC;
SELECT * FROM vw_daily_fraud_trends ORDER BY transaction_day ASC;
