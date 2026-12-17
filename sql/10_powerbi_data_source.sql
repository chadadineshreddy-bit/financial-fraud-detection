/*
 * 10_powerbi_data_source.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Purpose:
 *   Provide curated, Power BI-ready relational views avoiding redundant
 *   Power Query transformations and supporting a clean star-style model:
 *     1. vw_pbi_transactions_fact   -> Main Fact Table
 *     2. vw_pbi_accounts_dim        -> Synthetic Account Reference Dimension
 *     3. vw_pbi_simulation_time_dim -> Simulation Time Dimension (from step)
 *     4. vw_pbi_kpi_reconciliation  -> Baseline KPI validation table
 */

USE financial_fraud_db;

-- 1. Fact View: Transactions + Engineered Analytics + Rule-Based Investigation Signals
CREATE OR REPLACE VIEW vw_pbi_transactions_fact AS
SELECT
    t.transaction_id,
    t.step,
    t.type,
    ta.transaction_category,
    t.amount,
    t.nameOrig,
    t.oldbalanceOrg,
    t.newbalanceOrig,
    t.nameDest,
    t.oldbalanceDest,
    t.newbalanceDest,
    t.isFraud,
    ta.fraud_status,
    t.isFlaggedFraud,
    CASE
        WHEN t.isFlaggedFraud = 1 THEN 'Flagged'
        ELSE 'Not Flagged'
    END AS flagged_status,
    ta.transaction_day,
    ta.transaction_hour_proxy,
    ta.origin_balance_change,
    ta.destination_balance_change,
    ta.origin_balance_error,
    ta.destination_balance_error,
    ta.is_high_value_transaction,
    CASE
        WHEN t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0 THEN 1
        ELSE 0
    END AS empties_origin_balance_flag,
    CASE
        WHEN ABS(ta.origin_balance_error) > 0.01
          OR (LEFT(t.nameDest, 1) <> 'M' AND ABS(ta.destination_balance_error) > 0.01)
        THEN 1
        ELSE 0
    END AS non_merchant_balance_inconsistency_flag,
    -- Rule-based investigation signal (strictly distinct from actual isFraud label)
    CASE
        WHEN ta.is_high_value_transaction = 1
          OR (t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0 AND t.type IN ('TRANSFER', 'CASH_OUT'))
          OR t.isFlaggedFraud = 1
        THEN 1
        ELSE 0
    END AS suspicious_indicator_flag,
    CASE
        WHEN t.isFlaggedFraud = 1 THEN 'Legacy Rule Flagged'
        WHEN ta.is_high_value_transaction = 1
             AND t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0
             AND t.type IN ('TRANSFER', 'CASH_OUT')
        THEN 'High-Value + Origin Depleted'
        WHEN ta.is_high_value_transaction = 1 AND t.type IN ('TRANSFER', 'CASH_OUT')
        THEN 'High-Value Transfer/Cash-Out'
        WHEN t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0 AND t.type IN ('TRANSFER', 'CASH_OUT')
        THEN 'Origin Balance Depleted'
        WHEN ta.is_high_value_transaction = 1
        THEN 'High-Value Other Channel'
        ELSE 'No Primary Risk Signal'
    END AS suspicious_indicator_category
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id;


-- 2. Dimension View: Synthetic Accounts (No fabricated PII)
CREATE OR REPLACE VIEW vw_pbi_accounts_dim AS
SELECT
    account_id,
    account_identifier,
    account_role,
    account_entity_type,
    first_seen_step,
    last_seen_step
FROM accounts;


-- 3. Dimension View: Simulation Time Hierarchy (Derived from step)
CREATE OR REPLACE VIEW vw_pbi_simulation_time_dim AS
SELECT DISTINCT
    t.step,
    ta.transaction_day,
    ta.transaction_hour_proxy,
    CONCAT('Day ', LPAD(ta.transaction_day, 2, '0')) AS simulation_day_label,
    CONCAT(LPAD(ta.transaction_hour_proxy, 2, '0'), ':00') AS simulation_hour_label
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id;


-- 4. Validation View: MySQL Baseline for Power BI Reconciliation (Task 9)
CREATE OR REPLACE VIEW vw_pbi_kpi_reconciliation AS
SELECT
    COUNT(*) AS total_transactions,
    ROUND(SUM(amount), 2) AS total_transaction_value,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_transactions,
    SUM(CASE WHEN isFraud = 0 THEN 1 ELSE 0 END) AS non_fraud_transactions,
    ROUND(SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS total_fraudulent_amount,
    ROUND(AVG(amount), 2) AS avg_transaction_amount,
    SUM(is_high_value_transaction) AS high_value_transactions,
    SUM(isFlaggedFraud) AS flagged_transactions,
    SUM(suspicious_indicator_flag) AS suspicious_transactions,
    COUNT(DISTINCT nameOrig) AS total_origin_accounts,
    COUNT(DISTINCT nameDest) AS total_destination_accounts
FROM vw_pbi_transactions_fact;
