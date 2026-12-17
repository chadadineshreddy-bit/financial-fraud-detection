# Database Design — Financial Fraud Detection & Transaction Intelligence

## 1. Database Architecture

The relational storage layer runs on **MySQL 8.0+** using the **InnoDB** storage engine with `utf8mb4` encoding (`utf8mb4_0900_ai_ci`) inside the `financial_fraud_db` database. The schema separates immutable PaySim transaction records (`transactions`), derived analytical features (`transaction_analytics`), synthetic account references (`accounts`), and batch load audit logs (`etl_load_log`).

```mermaid
erDiagram
    accounts ||--o{ transactions : "nameOrig -> account_identifier"
    accounts ||--o{ transactions : "nameDest -> account_identifier"
    transactions ||--|| transaction_analytics : "transaction_id (1:1)"

    accounts {
        BIGINT_UNSIGNED account_id PK
        VARCHAR_32 account_identifier UK
        ENUM account_role "ORIGIN | DESTINATION | BOTH"
        ENUM account_entity_type "CUSTOMER | MERCHANT | OTHER"
        INT first_seen_step
        INT last_seen_step
    }

    transactions {
        BIGINT_UNSIGNED transaction_id PK
        INT step
        VARCHAR_20 type
        DECIMAL_18_2 amount
        VARCHAR_32 nameOrig FK
        DECIMAL_18_2 oldbalanceOrg
        DECIMAL_18_2 newbalanceOrig
        VARCHAR_32 nameDest FK
        DECIMAL_18_2 oldbalanceDest
        DECIMAL_18_2 newbalanceDest
        TINYINT isFraud
        TINYINT isFlaggedFraud
    }

    transaction_analytics {
        BIGINT_UNSIGNED transaction_id PK_FK
        INT transaction_day
        TINYINT transaction_hour_proxy
        DECIMAL_18_2 origin_balance_change
        DECIMAL_18_2 destination_balance_change
        DECIMAL_18_2 origin_balance_error
        DECIMAL_18_2 destination_balance_error
        TINYINT is_high_value_transaction
        VARCHAR_40 transaction_category
        VARCHAR_20 fraud_status
    }

    etl_load_log {
        BIGINT_UNSIGNED load_id PK
        VARCHAR_255 source_file
        INT batch_number
        INT rows_processed
        ENUM status "SUCCESS | FAILED"
        TEXT error_message
        TIMESTAMP loaded_at
    }
```

---

## 2. Table Descriptions & Column Definitions

### 2.1 `accounts` (Synthetic Account Reference Table)
Derived strictly from unique `nameOrig` and `nameDest` values observed in the PaySim dataset. **No real-world PII (names, phone numbers, addresses) is fabricated.**

| Column | MySQL Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `account_id` | `BIGINT UNSIGNED` | `PRIMARY KEY AUTO_INCREMENT` | Surrogate account key. |
| `account_identifier` | `VARCHAR(32)` | `NOT NULL UNIQUE` | Synthetic PaySim account ID (`C*`, `M*`). |
| `account_role` | `ENUM('ORIGIN','DESTINATION','BOTH')` | `NOT NULL` | Differentiates accounts initiating vs. receiving transactions. |
| `account_entity_type` | `ENUM('CUSTOMER','MERCHANT','OTHER')` | `NOT NULL` | Prefix-based PaySim classification (`C` vs `M`). |
| `first_seen_step` | `INT` | `NOT NULL`, `CHECK (>= 1)` | Earliest simulation step observed for the account. |
| `last_seen_step` | `INT` | `NOT NULL`, `CHECK (>= first_seen_step)` | Latest simulation step observed for the account. |
| `created_at` | `TIMESTAMP` | `NOT NULL DEFAULT CURRENT_TIMESTAMP` | Row creation timestamp. |
| `updated_at` | `TIMESTAMP` | `NOT NULL ON UPDATE CURRENT_TIMESTAMP` | Last upsert timestamp. |

### 2.2 `transactions` (Core PaySim Transaction Ledger)
Preserves all 11 original PaySim columns alongside a deterministic `transaction_id` (1-based row index from `cleaned_transactions.csv`) to guarantee idempotent reruns.

| Column | MySQL Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `transaction_id` | `BIGINT UNSIGNED` | `PRIMARY KEY` | Deterministic unique transaction identifier. |
| `step` | `INT` | `NOT NULL`, `CHECK (step >= 1)` | Simulation hour index (`1` step = `1` hour). |
| `type` | `VARCHAR(20)` | `NOT NULL`, `CHECK IN (5 PaySim types)` | Transaction channel (`CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, `TRANSFER`). |
| `amount` | `DECIMAL(18, 2)` | `NOT NULL`, `CHECK (amount >= 0)` | Transaction amount with exact fixed-point decimal precision. |
| `nameOrig` | `VARCHAR(32)` | `NOT NULL`, `FK -> accounts(account_identifier)` | Originator synthetic account identifier. |
| `oldbalanceOrg` | `DECIMAL(18, 2)` | `NOT NULL` | Originator balance prior to transaction. |
| `newbalanceOrig` | `DECIMAL(18, 2)` | `NOT NULL` | Originator balance after transaction. |
| `nameDest` | `VARCHAR(32)` | `NOT NULL`, `FK -> accounts(account_identifier)` | Recipient synthetic account identifier. |
| `oldbalanceDest` | `DECIMAL(18, 2)` | `NOT NULL` | Recipient balance prior to transaction. |
| `newbalanceDest` | `DECIMAL(18, 2)` | `NOT NULL` | Recipient balance after transaction. |
| `isFraud` | `TINYINT` | `NOT NULL`, `CHECK IN (0, 1)` | Simulated fraud ground-truth flag. |
| `isFlaggedFraud` | `TINYINT` | `NOT NULL`, `CHECK IN (0, 1)` | Legacy rule-based alert flag. |

### 2.3 `transaction_analytics` (Engineered Feature Table)
Stores all 9 engineered Phase 3 indicators (`transaction_category` explicitly retained rather than discarded) in a strict 1-to-1 relationship with `transactions`.

| Column | MySQL Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `transaction_id` | `BIGINT UNSIGNED` | `PRIMARY KEY`, `FK -> transactions(transaction_id) ON DELETE CASCADE` | 1-to-1 key linking to `transactions`. |
| `transaction_day` | `INT` | `NOT NULL`, `CHECK (>= 1)` | 1-indexed simulation day derived from `step`. |
| `transaction_hour_proxy` | `TINYINT` | `NOT NULL`, `CHECK (0..23)` | Proxy hour within a 24-step simulation cycle. |
| `origin_balance_change` | `DECIMAL(18, 2)` | `NOT NULL` | `oldbalanceOrg - newbalanceOrig`. |
| `destination_balance_change` | `DECIMAL(18, 2)` | `NOT NULL` | `newbalanceDest - oldbalanceDest`. |
| `origin_balance_error` | `DECIMAL(18, 2)` | `NOT NULL` | Expected vs. observed post-transaction origin balance error. |
| `destination_balance_error` | `DECIMAL(18, 2)` | `NOT NULL` | Expected vs. observed post-transaction destination balance error. |
| `is_high_value_transaction` | `TINYINT` | `NOT NULL`, `CHECK IN (0, 1)` | Distribution-based (`p95`) high-value indicator. |
| `transaction_category` | `VARCHAR(40)` | `NOT NULL` | Human-readable channel label. |
| `fraud_status` | `VARCHAR(20)` | `NOT NULL`, `CHECK IN ('Fraud','Non-Fraud')` | Human-readable label mapped from `isFraud`. |

---

## 3. Constraint Philosophy & Relationships
- **1-to-1 (`transactions` ↔ `transaction_analytics`):** `transaction_analytics.transaction_id` serves as both `PRIMARY KEY` and `FOREIGN KEY` referencing `transactions(transaction_id)` with `ON DELETE CASCADE`, ensuring every analytics row corresponds to exactly one transaction.
- **Many-to-1 (`transactions` → `accounts`):** Both `nameOrig` and `nameDest` reference `accounts(account_identifier)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`).
- **Simulation-Aware Constraints:** Balance-equation `CHECK` constraints (`oldbalance - amount = newbalance`) are intentionally **not** enforced at the database level because PaySim legitimately contains balance simulation discrepancies (such as untracked `M*` merchant destination balances).

---

## 4. Indexing Strategy & Query Performance

| Table | Index Name | Columns | Analytical Purpose |
| :--- | :--- | :--- | :--- |
| `transactions` | `idx_tx_step` | `(step)` | Speeds up time-step filtering and hourly/daily trend scans. |
| `transactions` | `idx_tx_type` | `(type)` | Accelerates channel-level breakdowns. |
| `transactions` | `idx_tx_amount` | `(amount)` | Supports threshold filtering, sorting, and top-exposure queries. |
| `transactions` | `idx_tx_is_fraud` | `(isFraud)` | Enables fast index seek on rare `isFraud = 1` rows without scanning all legitimate rows. |
| `transactions` | `idx_tx_name_orig` | `(nameOrig)` | Supports originator account velocity and repeat profiling. |
| `transactions` | `idx_tx_name_dest` | `(nameDest)` | Supports destination aggregation and fan-in investigations. |
| `transactions` | `idx_tx_type_fraud_amount` | `(type, isFraud, amount)` | Covering index for channel fraud rates and `SUM(amount)` exposure queries. |
| `transactions` | `idx_tx_step_fraud` | `(step, isFraud)` | Optimizes time-series fraud grouping queries. |
| `transaction_analytics` | `idx_ta_day_hour` | `(transaction_day, transaction_hour_proxy)` | Supports day/hour risk heatmaps. |
| `transaction_analytics` | `idx_ta_high_value_fraud` | `(is_high_value_transaction, fraud_status)` | Speeds up high-value segment vs. fraud status aggregations. |
| `accounts` | `idx_accounts_role` | `(account_role)` | Filters `ORIGIN`, `DESTINATION`, and `BOTH` account cohorts. |
| `accounts` | `idx_accounts_entity_type` | `(account_entity_type)` | Separates `CUSTOMER` vs. `MERCHANT` account analysis. |

---

## 5. ETL Workflow (`src/data_loader.py`)
1. Read `data/processed/cleaned_transactions.csv` in configurable chunks (`batch_size=25,000`).
2. Validate all 20 expected columns (`REQUIRED_COLUMNS + ENGINEERED_COLUMNS`) via `validate_cleaned_columns()`.
3. Extract unique origin/destination accounts per chunk in `build_account_batch()`, resolving `ORIGIN` / `DESTINATION` / `BOTH` roles and `CUSTOMER` / `MERCHANT` entity types.
4. Inside an explicit database transaction per batch:
   - Upsert `accounts` first (updating `account_role` to `'BOTH'` if an account later appears in the opposite role, and expanding `first_seen_step` / `last_seen_step` bounds).
   - Upsert `transactions` using deterministic `transaction_id` (`ON DUPLICATE KEY UPDATE`).
   - Upsert `transaction_analytics` using matching `transaction_id` (`ON DUPLICATE KEY UPDATE`).
   - `INSERT IGNORE` is **never used**, ensuring constraint errors fail loudly, trigger `conn.rollback()`, and log `FAILED` batches into `etl_load_log`.
5. Run `reconcile_csv_and_mysql()` and `sql/03_data_quality_checks.sql` to verify 100% parity between CSV and MySQL.

---

## 6. Data Validation & Reconciliation Results
- **Execution Status:** **Completed & Verified on MySQL 8.4.9 (`financial_fraud_db`).**
- **Table Counts (`sql/03_data_quality_checks.sql`):**
  - `accounts`: **`9,073,900`** (`ORIGIN | CUSTOMER`: `6,351,538`; `DESTINATION | MERCHANT`: `2,150,401`; `DESTINATION | CUSTOMER`: `570,192`; `BOTH | CUSTOMER`: `1,769`)
  - `transactions`: **`6,362,620`** (`distinct_transaction_id_count = 6,362,620`)
  - `transaction_analytics`: **`6,362,620`** (`0` missing analytics joins)
- **CSV-to-MySQL Parity (`reconcile_csv_and_mysql()`):** **`reconciled = True`** (`row_count = 6,362,620`, `fraud_count = 8,213`, `non_fraud_count = 6,354,407`, `total_amount = 1,144,392,944,759.77`, `0` nulls, `0` missing origin/destination FK references).
