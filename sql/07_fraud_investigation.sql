/*
 * 07_fraud_investigation.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Purpose:
 *   10 targeted fraud investigation queries (Task 5).
 *   Note: Matching a suspicious indicator is an investigation signal, NOT
 *   automatic proof of fraud. `isFraud` represents PaySim's simulated label.
 */

USE financial_fraud_db;

-- 1. High-Value Transfers
-- Business Question: How many high-value TRANSFER transactions occur, and how many are labelled fraud?
SELECT
    COUNT(*) AS matching_transactions,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS actual_fraud_count,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS precision_pct,
    ROUND(SUM(t.amount), 2) AS total_matching_value,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value
FROM transactions t
INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
WHERE t.type = 'TRANSFER'
  AND ta.is_high_value_transaction = 1;

-- 2. High-Value Cash Withdrawals (CASH_OUT)
-- Business Question: What is the fraud concentration among high-value CASH_OUT transactions?
SELECT
    COUNT(*) AS matching_transactions,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS actual_fraud_count,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS precision_pct,
    ROUND(SUM(t.amount), 2) AS total_matching_value,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value
FROM transactions t
INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
WHERE t.type = 'CASH_OUT'
  AND ta.is_high_value_transaction = 1;

-- 3. Transactions That Empty Origin Accounts
-- Business Question: How often do transactions drain a non-zero originator balance to zero?
SELECT
    t.type,
    COUNT(*) AS emptied_origin_count,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS actual_fraud_count,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS precision_pct,
    ROUND(SUM(t.amount), 2) AS total_amount
FROM transactions t
WHERE t.oldbalanceOrg > 0
  AND t.newbalanceOrig = 0
GROUP BY t.type
ORDER BY actual_fraud_count DESC;

-- 4. Repeated Transactions Involving the Same Origin Account
-- Business Question: Which origin accounts execute multiple transactions, and do they exhibit fraud?
SELECT
    nameOrig AS origin_account,
    COUNT(*) AS tx_count,
    ROUND(SUM(amount), 2) AS total_amount,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count
FROM transactions
GROUP BY nameOrig
HAVING COUNT(*) > 1
ORDER BY fraud_count DESC, tx_count DESC
LIMIT 50;

-- 5. Accounts Receiving Multiple Transfers
-- Business Question: Which destination accounts receive repeated peer-to-peer transfers?
SELECT
    nameDest AS destination_account,
    COUNT(*) AS transfer_count,
    ROUND(SUM(amount), 2) AS total_received_amount,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_transfer_count
FROM transactions
WHERE type = 'TRANSFER'
GROUP BY nameDest
HAVING COUNT(*) > 1
ORDER BY fraud_transfer_count DESC, transfer_count DESC
LIMIT 50;

-- 6. Transactions With Unusual Balance Movements
-- Business Question: Identify non-CASH_IN rows where originator balance unexpectedly increases.
SELECT
    t.type,
    COUNT(*) AS unusual_balance_count,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS actual_fraud_count,
    ROUND(SUM(t.amount), 2) AS total_amount
FROM transactions t
INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
WHERE t.type <> 'CASH_IN'
  AND ta.origin_balance_change < 0
GROUP BY t.type
ORDER BY unusual_balance_count DESC;

-- 7. Transactions With Both High Amount and Non-Merchant Balance Inconsistency
-- Business Question: How risky are transactions combining high value with balance reconciliation error?
SELECT
    COUNT(*) AS matching_transactions,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS actual_fraud_count,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS precision_pct,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value
FROM transactions t
INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
INNER JOIN accounts ad ON t.nameDest = ad.account_identifier
WHERE ta.is_high_value_transaction = 1
  AND (
      ABS(ta.origin_balance_error) > 0.01
      OR (ad.account_entity_type <> 'MERCHANT' AND ABS(ta.destination_balance_error) > 0.01)
  );

-- 8. Fraudulent Transactions by Simulation Hour Proxy (0-23)
-- Business Question: Which simulated hours show elevated fraud count and fraud rate?
SELECT
    ta.transaction_hour_proxy,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value
FROM transactions t
INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
GROUP BY ta.transaction_hour_proxy
ORDER BY ta.transaction_hour_proxy ASC;

-- 9. Fraudulent Transactions by Simulation Day
-- Business Question: How does simulated fraud volume and exposure fluctuate across simulation days?
SELECT
    ta.transaction_day,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value
FROM transactions t
INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
GROUP BY ta.transaction_day
ORDER BY ta.transaction_day ASC;

-- 10. Accounts Appearing in Both Origin and Destination Roles
-- Business Question: Do pass-through accounts (role = 'BOTH') show elevated fraud involvement?
SELECT
    a.account_identifier,
    a.account_entity_type,
    a.first_seen_step,
    a.last_seen_step,
    COUNT(DISTINCT t.transaction_id) AS involved_tx_count,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_tx_count,
    ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_exposure_value
FROM accounts a
INNER JOIN transactions t
    ON a.account_identifier = t.nameOrig OR a.account_identifier = t.nameDest
WHERE a.account_role = 'BOTH'
GROUP BY a.account_identifier, a.account_entity_type, a.first_seen_step, a.last_seen_step
ORDER BY fraud_tx_count DESC, involved_tx_count DESC
LIMIT 50;
