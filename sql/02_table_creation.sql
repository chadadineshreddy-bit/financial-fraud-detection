/*
 * 02_table_creation.sql
 * Project: Financial Fraud Detection & Transaction Intelligence
 * Target Engine: MySQL 8.0+
 *
 * Schema Design Summary:
 *   1. accounts: Synthetic account reference table derived solely from unique
 *      nameOrig and nameDest identifiers present in PaySim (no fabricated PII).
 *   2. transactions: Core financial ledger preserving all 11 original PaySim
 *      columns plus a deterministic BIGINT transaction_id.
 *   3. transaction_analytics: 1-to-1 analytical feature table preserving all 9
 *      engineered Phase 3 features linked via transaction_id FK.
 *   4. etl_load_log: Audit log tracking batch execution status and counts.
 */

USE financial_fraud_db;

-- 1. Synthetic Account Reference Table
CREATE TABLE IF NOT EXISTS accounts (
    account_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    account_identifier VARCHAR(32) NOT NULL,
    account_role ENUM('ORIGIN', 'DESTINATION', 'BOTH') NOT NULL,
    account_entity_type ENUM('CUSTOMER', 'MERCHANT', 'OTHER') NOT NULL,
    first_seen_step INT NOT NULL,
    last_seen_step INT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT pk_accounts PRIMARY KEY (account_id),
    CONSTRAINT uq_accounts_identifier UNIQUE (account_identifier),
    CONSTRAINT chk_accounts_steps CHECK (first_seen_step >= 1 AND last_seen_step >= first_seen_step)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE INDEX idx_accounts_role ON accounts (account_role);
CREATE INDEX idx_accounts_entity_type ON accounts (account_entity_type);


-- 2. Core Financial Transactions Table (Original 11 PaySim Columns + transaction_id)
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id BIGINT UNSIGNED NOT NULL,
    step INT NOT NULL,
    type VARCHAR(20) NOT NULL,
    amount DECIMAL(18, 2) NOT NULL,
    nameOrig VARCHAR(32) NOT NULL,
    oldbalanceOrg DECIMAL(18, 2) NOT NULL,
    newbalanceOrig DECIMAL(18, 2) NOT NULL,
    nameDest VARCHAR(32) NOT NULL,
    oldbalanceDest DECIMAL(18, 2) NOT NULL,
    newbalanceDest DECIMAL(18, 2) NOT NULL,
    isFraud TINYINT NOT NULL,
    isFlaggedFraud TINYINT NOT NULL,
    CONSTRAINT pk_transactions PRIMARY KEY (transaction_id),
    CONSTRAINT fk_tx_origin_account FOREIGN KEY (nameOrig)
        REFERENCES accounts (account_identifier)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_tx_dest_account FOREIGN KEY (nameDest)
        REFERENCES accounts (account_identifier)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT chk_tx_step CHECK (step >= 1),
    CONSTRAINT chk_tx_type CHECK (type IN ('CASH_IN', 'CASH_OUT', 'DEBIT', 'PAYMENT', 'TRANSFER')),
    CONSTRAINT chk_tx_amount CHECK (amount >= 0),
    CONSTRAINT chk_tx_is_fraud CHECK (isFraud IN (0, 1)),
    CONSTRAINT chk_tx_is_flagged CHECK (isFlaggedFraud IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Single-column analytical & lookup indexes
CREATE INDEX idx_tx_step ON transactions (step);
CREATE INDEX idx_tx_type ON transactions (type);
CREATE INDEX idx_tx_amount ON transactions (amount);
CREATE INDEX idx_tx_is_fraud ON transactions (isFraud);
CREATE INDEX idx_tx_name_orig ON transactions (nameOrig);
CREATE INDEX idx_tx_name_dest ON transactions (nameDest);

-- Composite indexes for channel risk and temporal fraud investigations
CREATE INDEX idx_tx_type_fraud_amount ON transactions (type, isFraud, amount);
CREATE INDEX idx_tx_step_fraud ON transactions (step, isFraud);


-- 3. Engineered Analytical Features Table (1-to-1 with transactions)
CREATE TABLE IF NOT EXISTS transaction_analytics (
    transaction_id BIGINT UNSIGNED NOT NULL,
    transaction_day INT NOT NULL,
    transaction_hour_proxy TINYINT NOT NULL,
    origin_balance_change DECIMAL(18, 2) NOT NULL,
    destination_balance_change DECIMAL(18, 2) NOT NULL,
    origin_balance_error DECIMAL(18, 2) NOT NULL,
    destination_balance_error DECIMAL(18, 2) NOT NULL,
    is_high_value_transaction TINYINT NOT NULL,
    transaction_category VARCHAR(40) NOT NULL,
    fraud_status VARCHAR(20) NOT NULL,
    CONSTRAINT pk_transaction_analytics PRIMARY KEY (transaction_id),
    CONSTRAINT fk_ta_transaction FOREIGN KEY (transaction_id)
        REFERENCES transactions (transaction_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT chk_ta_day CHECK (transaction_day >= 1),
    CONSTRAINT chk_ta_hour_proxy CHECK (transaction_hour_proxy BETWEEN 0 AND 23),
    CONSTRAINT chk_ta_high_value CHECK (is_high_value_transaction IN (0, 1)),
    CONSTRAINT chk_ta_fraud_status CHECK (fraud_status IN ('Fraud', 'Non-Fraud'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE INDEX idx_ta_day_hour ON transaction_analytics (transaction_day, transaction_hour_proxy);
CREATE INDEX idx_ta_high_value_fraud ON transaction_analytics (is_high_value_transaction, fraud_status);


-- 4. ETL Load Audit Log
CREATE TABLE IF NOT EXISTS etl_load_log (
    load_id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    source_file VARCHAR(255) NOT NULL,
    batch_number INT NOT NULL,
    rows_processed INT NOT NULL,
    status ENUM('SUCCESS', 'FAILED') NOT NULL,
    error_message TEXT NULL,
    loaded_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT pk_etl_load_log PRIMARY KEY (load_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- Verify tables created
SHOW TABLES;
