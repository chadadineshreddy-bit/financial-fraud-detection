/*
 * 05_advanced_analysis.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Database: financial_fraud_db (MySQL 8.0+)
 *
 * Includes:
 *   - Section A: Intermediate SQL Analysis (Task 3 — 10 Business Questions)
 *   - Section B: Advanced MySQL 8.0 Analysis (Task 4 — CTEs & Window Functions)
 */

USE financial_fraud_db;

-- ============================================================================
-- SECTION A: INTERMEDIATE SQL ANALYSIS (TASK 3)
-- ============================================================================

-- Q1. Which transaction type has the highest transaction volume?
SELECT
    type,
    COUNT(*) AS transaction_volume
FROM transactions
GROUP BY type
ORDER BY transaction_volume DESC
LIMIT 1;

-- Q2. Which transaction type has the highest simulated fraud count?
SELECT
    type,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count
FROM transactions
GROUP BY type
ORDER BY fraud_count DESC
LIMIT 1;

-- Q3. Which transaction type has the highest simulated fraud rate?
SELECT
    type,
    COUNT(*) AS total_transactions,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count,
    ROUND(SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*), 4) AS fraud_rate_pct
FROM transactions
GROUP BY type
HAVING COUNT(*) > 0
ORDER BY fraud_rate_pct DESC;

-- Q4. What is the total fraudulent transaction value?
SELECT
    ROUND(SUM(amount), 2) AS total_fraud_transaction_value
FROM transactions
WHERE isFraud = 1;

-- Q5. What is the average fraudulent transaction amount?
SELECT
    ROUND(AVG(amount), 2) AS avg_fraud_transaction_amount
FROM transactions
WHERE isFraud = 1;

-- Q6. Which simulation days have the highest transaction volume?
SELECT
    ta.transaction_day,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(t.amount), 2) AS total_transaction_value,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id
GROUP BY ta.transaction_day
ORDER BY transaction_volume DESC
LIMIT 10;

-- Q7. What percentage of total transaction value is associated with simulated fraud?
SELECT
    ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS fraud_value,
    ROUND(SUM(amount), 2) AS total_value,
    ROUND(
        SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END) * 100.0 / NULLIF(SUM(amount), 0),
        4
    ) AS fraud_value_share_pct
FROM transactions;

-- Q8. How many transactions have unusually high amounts (distribution-based p95)?
SELECT
    COUNT(*) AS high_value_transaction_count,
    SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS high_value_fraud_count
FROM transactions t
INNER JOIN transaction_analytics ta
    ON t.transaction_id = ta.transaction_id
WHERE ta.is_high_value_transaction = 1;

-- Q9. How many transactions have zero origin balance after the transaction?
SELECT
    COUNT(*) AS zero_post_origin_balance_count,
    SUM(CASE WHEN oldbalanceOrg > 0 AND newbalanceOrig = 0 THEN 1 ELSE 0 END) AS emptied_non_zero_origin_count,
    SUM(CASE WHEN oldbalanceOrg > 0 AND newbalanceOrig = 0 AND isFraud = 1 THEN 1 ELSE 0 END) AS emptied_origin_fraud_count
FROM transactions
WHERE newbalanceOrig = 0;

-- Q10. How many flagged transactions are actually labelled as simulated fraud?
SELECT
    COUNT(*) AS total_flagged_transactions,
    SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS flagged_and_fraud_count,
    SUM(CASE WHEN isFraud = 0 THEN 1 ELSE 0 END) AS flagged_but_non_fraud_count,
    (
        SELECT COUNT(*)
        FROM transactions sub
        WHERE sub.isFraud = 1 AND sub.isFlaggedFraud = 0
    ) AS unflagged_fraud_count
FROM transactions
WHERE isFlaggedFraud = 1;


-- ============================================================================
-- SECTION B: ADVANCED MYSQL 8.0 ANALYSIS (TASK 4)
-- ============================================================================

-- A1. Rank transaction types by total transaction value
WITH type_totals AS (
    SELECT
        type,
        COUNT(*) AS transaction_count,
        ROUND(SUM(amount), 2) AS total_transaction_value
    FROM transactions
    GROUP BY type
)
SELECT
    type,
    transaction_count,
    total_transaction_value,
    RANK() OVER (ORDER BY total_transaction_value DESC) AS value_rank,
    DENSE_RANK() OVER (ORDER BY total_transaction_value DESC) AS value_dense_rank
FROM type_totals
ORDER BY value_rank;

-- A2. Identify the top 10 highest-value transactions
WITH ranked_transactions AS (
    SELECT
        t.transaction_id,
        t.step,
        t.type,
        t.amount,
        t.nameOrig,
        t.nameDest,
        t.isFraud,
        t.isFlaggedFraud,
        ROW_NUMBER() OVER (ORDER BY t.amount DESC, t.transaction_id ASC) AS amount_rn
    FROM transactions t
)
SELECT *
FROM ranked_transactions
WHERE amount_rn <= 10
ORDER BY amount_rn;

-- A3. Calculate cumulative transaction value by simulation day
WITH daily_totals AS (
    SELECT
        ta.transaction_day,
        COUNT(*) AS daily_transactions,
        SUM(t.amount) AS daily_value,
        SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END) AS daily_fraud_value
    FROM transactions t
    INNER JOIN transaction_analytics ta
        ON t.transaction_id = ta.transaction_id
    GROUP BY ta.transaction_day
)
SELECT
    transaction_day,
    daily_transactions,
    ROUND(daily_value, 2) AS daily_value,
    ROUND(SUM(daily_value) OVER (ORDER BY transaction_day), 2) AS cumulative_transaction_value,
    ROUND(SUM(daily_fraud_value) OVER (ORDER BY transaction_day), 2) AS cumulative_fraud_value
FROM daily_totals
ORDER BY transaction_day;

-- A4. Calculate fraud percentage by transaction type (CTE + conditional aggregation)
WITH type_fraud_summary AS (
    SELECT
        type,
        COUNT(*) AS total_count,
        SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count,
        SUM(CASE WHEN isFraud = 0 THEN 1 ELSE 0 END) AS non_fraud_count,
        SUM(amount) AS total_value,
        SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END) AS fraud_value
    FROM transactions
    GROUP BY type
)
SELECT
    type,
    total_count,
    fraud_count,
    non_fraud_count,
    ROUND(fraud_count * 100.0 / NULLIF(total_count, 0), 4) AS fraud_pct,
    ROUND(fraud_value * 100.0 / NULLIF(total_value, 0), 4) AS fraud_value_pct
FROM type_fraud_summary
ORDER BY fraud_pct DESC;

-- A5. Compare transaction amounts with average transaction amounts by type (window AVG)
SELECT
    transaction_id,
    type,
    amount,
    ROUND(AVG(amount) OVER (PARTITION BY type), 2) AS type_avg_amount,
    ROUND(amount - AVG(amount) OVER (PARTITION BY type), 2) AS diff_from_type_avg,
    isFraud
FROM transactions
ORDER BY diff_from_type_avg DESC
LIMIT 50;

-- A6. Identify accounts with repeated transactions (origin & destination via accounts)
WITH account_tx_counts AS (
    SELECT
        a.account_identifier,
        a.account_role,
        a.account_entity_type,
        COUNT(t.transaction_id) AS origin_tx_count
    FROM accounts a
    LEFT JOIN transactions t
        ON a.account_identifier = t.nameOrig
    GROUP BY a.account_identifier, a.account_role, a.account_entity_type
)
SELECT
    account_identifier,
    account_role,
    account_entity_type,
    origin_tx_count
FROM account_tx_counts
WHERE origin_tx_count > 1
ORDER BY origin_tx_count DESC
LIMIT 50;

-- A7. Find accounts involved in multiple labelled fraudulent transactions
WITH origin_fraud AS (
    SELECT
        nameOrig AS account_identifier,
        'ORIGIN' AS role_context,
        COUNT(*) AS total_tx,
        SUM(isFraud) AS fraud_tx_count,
        ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS fraud_exposure
    FROM transactions
    GROUP BY nameOrig
    HAVING SUM(isFraud) > 1
),
dest_fraud AS (
    SELECT
        nameDest AS account_identifier,
        'DESTINATION' AS role_context,
        COUNT(*) AS total_tx,
        SUM(isFraud) AS fraud_tx_count,
        ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS fraud_exposure
    FROM transactions
    GROUP BY nameDest
    HAVING SUM(isFraud) > 1
)
SELECT * FROM origin_fraud
UNION ALL
SELECT * FROM dest_fraud
ORDER BY fraud_tx_count DESC, fraud_exposure DESC;

-- A8. Identify accounts with the highest transaction activity (ranked)
WITH combined_activity AS (
    SELECT nameOrig AS account_identifier, amount, isFraud FROM transactions
    UNION ALL
    SELECT nameDest AS account_identifier, amount, isFraud FROM transactions
),
account_rollup AS (
    SELECT
        account_identifier,
        COUNT(*) AS activity_count,
        ROUND(SUM(amount), 2) AS total_activity_value,
        SUM(isFraud) AS fraud_related_events
    FROM combined_activity
    GROUP BY account_identifier
)
SELECT
    account_identifier,
    activity_count,
    total_activity_value,
    fraud_related_events,
    RANK() OVER (ORDER BY activity_count DESC, total_activity_value DESC) AS activity_rank
FROM account_rollup
ORDER BY activity_rank
LIMIT 25;

-- A9. Rank suspicious transaction patterns by fraud precision and exposure
WITH pattern_flags AS (
    SELECT
        t.transaction_id,
        t.amount,
        t.isFraud,
        CASE WHEN t.type = 'TRANSFER' AND ta.is_high_value_transaction = 1 THEN 1 ELSE 0 END AS p_high_val_transfer,
        CASE WHEN t.type = 'CASH_OUT' AND ta.is_high_value_transaction = 1 THEN 1 ELSE 0 END AS p_high_val_cashout,
        CASE WHEN t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0 THEN 1 ELSE 0 END AS p_empties_origin,
        CASE WHEN ABS(ta.origin_balance_error) > 0.01 THEN 1 ELSE 0 END AS p_origin_bal_error
    FROM transactions t
    INNER JOIN transaction_analytics ta
        ON t.transaction_id = ta.transaction_id
),
pattern_summary AS (
    SELECT 'High-Value TRANSFER' AS pattern_name,
           SUM(p_high_val_transfer) AS matching_tx,
           SUM(CASE WHEN p_high_val_transfer = 1 AND isFraud = 1 THEN 1 ELSE 0 END) AS fraud_matches,
           SUM(CASE WHEN p_high_val_transfer = 1 AND isFraud = 1 THEN amount ELSE 0 END) AS fraud_exposure
    FROM pattern_flags
    UNION ALL
    SELECT 'High-Value CASH_OUT',
           SUM(p_high_val_cashout),
           SUM(CASE WHEN p_high_val_cashout = 1 AND isFraud = 1 THEN 1 ELSE 0 END),
           SUM(CASE WHEN p_high_val_cashout = 1 AND isFraud = 1 THEN amount ELSE 0 END)
    FROM pattern_flags
    UNION ALL
    SELECT 'Empties Origin Account',
           SUM(p_empties_origin),
           SUM(CASE WHEN p_empties_origin = 1 AND isFraud = 1 THEN 1 ELSE 0 END),
           SUM(CASE WHEN p_empties_origin = 1 AND isFraud = 1 THEN amount ELSE 0 END)
    FROM pattern_flags
    UNION ALL
    SELECT 'Origin Balance Error (>0.01)',
           SUM(p_origin_bal_error),
           SUM(CASE WHEN p_origin_bal_error = 1 AND isFraud = 1 THEN 1 ELSE 0 END),
           SUM(CASE WHEN p_origin_bal_error = 1 AND isFraud = 1 THEN amount ELSE 0 END)
    FROM pattern_flags
)
SELECT
    pattern_name,
    matching_tx,
    fraud_matches,
    ROUND(fraud_matches * 100.0 / NULLIF(matching_tx, 0), 4) AS precision_pct,
    ROUND(fraud_exposure, 2) AS fraud_exposure,
    RANK() OVER (ORDER BY fraud_matches * 1.0 / NULLIF(matching_tx, 0) DESC) AS precision_rank
FROM pattern_summary
ORDER BY precision_rank;

-- A10. Compare fraud and non-fraud transaction amounts by transaction type
SELECT
    type,
    COUNT(*) AS total_tx,
    ROUND(AVG(CASE WHEN isFraud = 1 THEN amount END), 2) AS avg_fraud_amount,
    ROUND(AVG(CASE WHEN isFraud = 0 THEN amount END), 2) AS avg_non_fraud_amount,
    ROUND(MAX(CASE WHEN isFraud = 1 THEN amount END), 2) AS max_fraud_amount,
    ROUND(MAX(CASE WHEN isFraud = 0 THEN amount END), 2) AS max_non_fraud_amount
FROM transactions
GROUP BY type
ORDER BY type;

-- Bonus Window Sequence Query (LAG / LEAD): Step-to-step gaps for repeat origin accounts
WITH repeat_origins AS (
    SELECT nameOrig
    FROM transactions
    GROUP BY nameOrig
    HAVING COUNT(*) > 1
)
SELECT
    t.nameOrig,
    t.transaction_id,
    t.step,
    LAG(t.step) OVER (PARTITION BY t.nameOrig ORDER BY t.step, t.transaction_id) AS prev_step,
    LEAD(t.step) OVER (PARTITION BY t.nameOrig ORDER BY t.step, t.transaction_id) AS next_step,
    t.type,
    t.amount,
    t.isFraud
FROM transactions t
INNER JOIN repeat_origins ro
    ON t.nameOrig = ro.nameOrig
ORDER BY t.nameOrig, t.step
LIMIT 100;
