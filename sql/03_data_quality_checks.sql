/*
 * 03_data_quality_checks.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Target Engine: MySQL 8.0+
 *
 * Purpose:
 *   Post-load reconciliation and integrity verification across `transactions`,
 *   `transaction_analytics`, and `accounts`. Compare these outputs directly
 *   against data/processed/cleaned_transactions.csv.
 */

USE financial_fraud_db;

-- 1. Table Record Counts & Unique ID Check
SELECT
    (SELECT COUNT(*) FROM transactions) AS transactions_row_count,
    (SELECT COUNT(DISTINCT transaction_id) FROM transactions) AS distinct_transaction_ids,
    (SELECT COUNT(*) FROM transaction_analytics) AS analytics_row_count,
    (SELECT COUNT(*) FROM accounts) AS accounts_row_count;

-- 2. 1-to-1 Relationship Parity (Orphan / Missing Analytics Records)
SELECT
    SUM(CASE WHEN ta.transaction_id IS NULL THEN 1 ELSE 0 END) AS transactions_missing_analytics
FROM transactions t
LEFT JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id;

-- 3. Referential Integrity Audit for Origin & Destination Accounts
SELECT
    SUM(CASE WHEN ao.account_identifier IS NULL THEN 1 ELSE 0 END) AS missing_origin_accounts,
    SUM(CASE WHEN ad.account_identifier IS NULL THEN 1 ELSE 0 END) AS missing_dest_accounts
FROM transactions t
LEFT JOIN accounts ao ON t.nameOrig = ao.account_identifier
LEFT JOIN accounts ad ON t.nameDest = ad.account_identifier;

-- 4. Null Checks Across Core Transaction Columns
SELECT
    SUM(CASE WHEN transaction_id IS NULL THEN 1 ELSE 0 END) AS null_transaction_id,
    SUM(CASE WHEN step IS NULL THEN 1 ELSE 0 END) AS null_step,
    SUM(CASE WHEN type IS NULL THEN 1 ELSE 0 END) AS null_type,
    SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END) AS null_amount,
    SUM(CASE WHEN nameOrig IS NULL THEN 1 ELSE 0 END) AS null_nameOrig,
    SUM(CASE WHEN oldbalanceOrg IS NULL THEN 1 ELSE 0 END) AS null_oldbalanceOrg,
    SUM(CASE WHEN newbalanceOrig IS NULL THEN 1 ELSE 0 END) AS null_newbalanceOrig,
    SUM(CASE WHEN nameDest IS NULL THEN 1 ELSE 0 END) AS null_nameDest,
    SUM(CASE WHEN oldbalanceDest IS NULL THEN 1 ELSE 0 END) AS null_oldbalanceDest,
    SUM(CASE WHEN newbalanceDest IS NULL THEN 1 ELSE 0 END) AS null_newbalanceDest,
    SUM(CASE WHEN isFraud IS NULL THEN 1 ELSE 0 END) AS null_isFraud,
    SUM(CASE WHEN isFlaggedFraud IS NULL THEN 1 ELSE 0 END) AS null_isFlaggedFraud
FROM transactions;

-- 5. Fraud & Non-Fraud Reconciliation + Total Monetary Value
SELECT
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_transactions,
    SUM(CASE WHEN isFraud = 0 THEN 1 ELSE 0 END) AS non_fraud_transactions,
    SUM(CASE WHEN isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS flagged_fraud_transactions,
    ROUND(SUM(amount), 2) AS total_transaction_amount,
    ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS total_fraud_amount
FROM transactions;

-- 6. Fraud Label & Flag Validity Check
SELECT
    SUM(CASE WHEN isFraud NOT IN (0, 1) THEN 1 ELSE 0 END) AS invalid_is_fraud,
    SUM(CASE WHEN isFlaggedFraud NOT IN (0, 1) THEN 1 ELSE 0 END) AS invalid_is_flagged_fraud
FROM transactions;

-- 7. Transaction Type Distribution & Validity
SELECT
    type,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount), 2) AS total_amount,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count
FROM transactions
GROUP BY type
ORDER BY transaction_count DESC;

SELECT
    COUNT(*) AS invalid_transaction_type_rows
FROM transactions
WHERE type NOT IN ('CASH_IN', 'CASH_OUT', 'DEBIT', 'PAYMENT', 'TRANSFER');

-- 8. Account Role & Entity Type Summary
SELECT
    account_role,
    account_entity_type,
    COUNT(*) AS account_count
FROM accounts
GROUP BY account_role, account_entity_type
ORDER BY account_count DESC;
