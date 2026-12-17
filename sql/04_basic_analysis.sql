/*
 * 04_basic_analysis.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Includes:
 *   - Section A: Task 1 Pre-Analysis Database Verification
 *   - Section B: Task 2 Basic SQL Analysis Queries (10 Queries)
 */

USE financial_fraud_db;

-- ============================================================================
-- SECTION A: PRE-ANALYSIS DATABASE VERIFICATION (TASK 1)
-- ============================================================================

-- Verify database and required tables exist
SELECT DATABASE() AS active_database;
SHOW TABLES;

-- Verify row counts across core tables
SELECT
    (SELECT COUNT(*) FROM transactions) AS transactions_count,
    (SELECT COUNT(*) FROM transaction_analytics) AS analytics_count,
    (SELECT COUNT(*) FROM accounts) AS accounts_count;

-- Verify primary key & foreign key constraints exist
SELECT
    TABLE_NAME,
    CONSTRAINT_NAME,
    CONSTRAINT_TYPE
FROM information_schema.TABLE_CONSTRAINTS
WHERE TABLE_SCHEMA = 'financial_fraud_db'
  AND CONSTRAINT_TYPE IN ('PRIMARY KEY', 'FOREIGN KEY', 'UNIQUE')
ORDER BY TABLE_NAME, CONSTRAINT_TYPE;


-- ============================================================================
-- SECTION B: BASIC SQL ANALYSIS (TASK 2)
-- ============================================================================

-- 1. Retrieve all transactions (sample preview bounded to prevent Workbench overload)
SELECT
    transaction_id,
    step,
    type,
    amount,
    nameOrig,
    oldbalanceOrg,
    newbalanceOrig,
    nameDest,
    oldbalanceDest,
    newbalanceDest,
    isFraud,
    isFlaggedFraud
FROM transactions
ORDER BY transaction_id ASC
LIMIT 100;

-- 2. Retrieve the latest transactions by simulation step
SELECT
    transaction_id,
    step,
    type,
    amount,
    nameOrig,
    nameDest,
    isFraud,
    isFlaggedFraud
FROM transactions
ORDER BY step DESC, transaction_id DESC
LIMIT 100;

-- 3. Find simulated fraudulent transactions (isFraud = 1)
SELECT
    transaction_id,
    step,
    type,
    amount,
    nameOrig,
    oldbalanceOrg,
    newbalanceOrig,
    nameDest,
    isFlaggedFraud
FROM transactions
WHERE isFraud = 1
ORDER BY amount DESC
LIMIT 100;

-- 4. Find non-fraudulent transactions (isFraud = 0)
SELECT
    transaction_id,
    step,
    type,
    amount,
    nameOrig,
    nameDest
FROM transactions
WHERE isFraud = 0
ORDER BY transaction_id ASC
LIMIT 100;

-- 5. Filter transactions above a specified amount threshold (e.g., 200,000.00)
SELECT
    transaction_id,
    step,
    type,
    amount,
    nameOrig,
    nameDest,
    isFraud,
    isFlaggedFraud
FROM transactions
WHERE amount > 200000.00
ORDER BY amount DESC
LIMIT 100;

-- 6. Calculate total transaction volume
SELECT COUNT(*) AS total_transaction_volume
FROM transactions;

-- 7. Calculate total transaction value
SELECT ROUND(SUM(amount), 2) AS total_transaction_value
FROM transactions;

-- 8. Calculate average transaction amount
SELECT ROUND(AVG(amount), 2) AS average_transaction_amount
FROM transactions;

-- 9. Find minimum and maximum transaction amounts
SELECT
    ROUND(MIN(amount), 2) AS min_transaction_amount,
    ROUND(MAX(amount), 2) AS max_transaction_amount
FROM transactions;

-- 10. Count transactions by transaction type
SELECT
    type,
    COUNT(*) AS transaction_count
FROM transactions
GROUP BY type
ORDER BY transaction_count DESC;
