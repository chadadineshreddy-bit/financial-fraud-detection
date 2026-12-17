/*
 * 09_performance_analysis.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Purpose:
 *   Fair EXPLAIN / query execution plan comparison (Task 7).
 *   Compares query plans using IGNORE INDEX(...) as a controlled full-table-scan
 *   baseline against the indexed schema on the exact same dataset.
 *   Do NOT invent execution timings; inspect actual MySQL EXPLAIN output.
 */

USE financial_fraud_db;

-- 1. Fraud Filter Query (Indexed vs IGNORE INDEX baseline)
EXPLAIN
SELECT transaction_id, step, type, amount, nameOrig, nameDest
FROM transactions IGNORE INDEX (idx_tx_is_fraud, idx_tx_type_fraud_amount, idx_tx_step_fraud)
WHERE isFraud = 1;

EXPLAIN
SELECT transaction_id, step, type, amount, nameOrig, nameDest
FROM transactions
WHERE isFraud = 1;

-- 2. Composite Channel + Fraud + Amount Covering Index Check
EXPLAIN
SELECT
    type,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount), 2) AS total_amount
FROM transactions IGNORE INDEX (idx_tx_type, idx_tx_is_fraud, idx_tx_type_fraud_amount)
WHERE type = 'TRANSFER' AND isFraud = 1;

EXPLAIN
SELECT
    type,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount), 2) AS total_amount
FROM transactions
WHERE type = 'TRANSFER' AND isFraud = 1;

-- 3. Origin Account Lookup (Index Scan vs Full Table Scan)
EXPLAIN
SELECT transaction_id, step, type, amount, isFraud
FROM transactions IGNORE INDEX (idx_tx_name_orig)
WHERE nameOrig = 'C1231006815';

EXPLAIN
SELECT transaction_id, step, type, amount, isFraud
FROM transactions
WHERE nameOrig = 'C1231006815';

-- 4. Join Plan Between transactions and transaction_analytics
EXPLAIN
SELECT
    ta.transaction_day,
    COUNT(*) AS high_value_fraud_count,
    SUM(t.amount) AS total_exposure
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id
WHERE ta.is_high_value_transaction = 1
  AND t.isFraud = 1
GROUP BY ta.transaction_day;
