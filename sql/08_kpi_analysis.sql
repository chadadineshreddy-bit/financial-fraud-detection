/*
 * 08_kpi_analysis.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Purpose:
 *   Calculate all 15 standardized business KPIs (Task 6) using exact denominators
 *   and avoiding double-counting across joined tables.
 */

USE financial_fraud_db;

-- KPIs 1 to 10 & 15: Core Executive & Risk KPI Summary (Single Pass)
SELECT
    COUNT(*) AS kpi_01_total_transactions,
    ROUND(SUM(t.amount), 2) AS kpi_02_total_transaction_amount,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS kpi_03_total_fraudulent_transactions,
    ROUND(
        SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0),
        4
    ) AS kpi_04_fraud_rate_pct,
    ROUND(
        SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END),
        2
    ) AS kpi_05_total_fraudulent_transaction_amount,
    ROUND(AVG(t.amount), 2) AS kpi_06_average_transaction_amount,
    ROUND(AVG(CASE WHEN t.isFraud = 1 THEN t.amount END), 2) AS kpi_07_average_fraud_amount,
    ROUND(AVG(CASE WHEN t.isFraud = 0 THEN t.amount END), 2) AS kpi_08_average_non_fraud_amount,
    SUM(CASE WHEN ta.is_high_value_transaction = 1 THEN 1 ELSE 0 END) AS kpi_09_high_value_transaction_count,
    SUM(CASE WHEN t.isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS kpi_10_flagged_transaction_count,
    SUM(
        CASE
            WHEN ta.is_high_value_transaction = 1
              OR (t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0 AND t.type IN ('TRANSFER', 'CASH_OUT'))
              OR t.isFlaggedFraud = 1
            THEN 1
            ELSE 0
        END
    ) AS kpi_15_total_suspicious_transaction_count
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id;

-- KPIs 11 & 12: Transaction Volume & Fraud Rate by Type
SELECT
    type,
    COUNT(*) AS kpi_11_transaction_volume_by_type,
    ROUND(SUM(amount), 2) AS total_amount_by_type,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count_by_type,
    ROUND(
        SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0),
        4
    ) AS kpi_12_fraud_rate_by_type_pct
FROM transactions
GROUP BY type
ORDER BY kpi_11_transaction_volume_by_type DESC;

-- KPIs 13 & 14: Daily Transaction Volume & Daily Fraud Volume
SELECT
    ta.transaction_day,
    COUNT(*) AS kpi_13_daily_transaction_volume,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS kpi_14_daily_fraud_volume,
    ROUND(SUM(t.amount), 2) AS daily_transaction_value,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS daily_fraud_exposure
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id
GROUP BY ta.transaction_day
ORDER BY ta.transaction_day ASC;
