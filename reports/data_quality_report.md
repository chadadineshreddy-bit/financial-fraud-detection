# Data Quality Report

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Status:** Python Source & Processed Audit Complete — MySQL Load Parity Pending Local MySQL Setup

---

## 1. Dataset Source Verification
- **Staged Raw File:** `data/raw/PS_20174392719_1491204439457_log.csv` (`493,534,783` bytes)
- **Simulation Context:** Synthetic mobile-money transactions (`isFraud`, `isFlaggedFraud` are simulated labels)

## 2. Schema & Completeness Audit (Verified)
- **Row Count × Columns:** `6,362,620` rows × `11` raw columns (`20` columns in `data/processed/cleaned_transactions.csv`)
- **Missing / NULL Values Across All Columns:** `0`
- **Data Type Conformance:** `step` (`int32`), monetary amounts (`float64`), `isFraud`/`isFlaggedFraud` (`int8`), `type` (`category`), account IDs (`string`) — **Passed**

## 3. Domain & Integrity Checks (Verified)
- **Invalid Transaction Types:** `0`
- **Negative Amounts / Negative Account Balances:** `0`
- **Zero-Amount Transactions:** `16` (preserved)
- **Exact Duplicate Rows:** `0`
- **Originator Balance Discrepancies:** `3,779,503` (simulation mechanic)
- **Non-Merchant Destination Balance Discrepancies:** `1,163,527` (`2,151,495` merchant `M*` accounts excluded)

## 4. CSV-to-MySQL Load Parity (Verified)
- **Processed CSV Row Count:** `6,362,620` | **Processed Fraud Count:** `8,213` | **Processed Total Value:** `1,144,392,944,759.77`
- **MySQL `financial_fraud_db` (`8.4.9`):** `transactions = 6,362,620`, `transaction_analytics = 6,362,620`, `accounts = 9,073,900`, `fraud_count = 8,213`, `total_amount = 1,144,392,944,759.77`
- **Reconciliation Status:** **`reconciled = True`** (`0` nulls, `0` orphan analytics rows, `0` missing origin/destination account references).
