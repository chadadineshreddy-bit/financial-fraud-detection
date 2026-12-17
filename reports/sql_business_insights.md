# SQL Business Insights Report — Phase 6

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Database:** `financial_fraud_db` (MySQL 8.4.9)  
**Status:** Completed — Verified via `sql/03`–`sql/10`, `src/sql_analysis.py`, and `reports/sql_results/*.csv`

---

## 1. Executive Summary
All `6,362,620` cleaned transaction records (`9,073,900` unique synthetic accounts) loaded into `financial_fraud_db` with `100%` CSV-to-MySQL reconciliation. SQL investigation confirms `8,213` simulated fraud transactions (`0.1291%`) accounting for `12,056,415,427.84` in simulated exposure (`1.0535%` of `1,144,392,944,759.77` gross volume), concentrated exclusively in `TRANSFER` and `CASH_OUT`.

---

## 2. Transaction & Fraud Analysis (`reports/sql_results/fraud_summary.csv`)
- **Total Transactions:** `6,362,620` (`6,354,407` non-fraud; `8,213` simulated fraud)
- **Gross Monetary Volume:** `1,144,392,944,759.77` | **Mean Ticket:** `179,861.90`
- **Fraud Exposure (`isFraud = 1`):** `12,056,415,427.84` | **Mean Fraud Ticket:** `1,467,967.30` (vs. `178,197.04` non-fraud)
- **Flagged vs. Actual Fraud:** `isFlaggedFraud = 1` caught `16` transactions (`16/16` were `isFraud = 1` inside `TRANSFER`, leaving `8,197` simulated frauds unflagged).

---

## 3. Transaction Type Insights (`reports/sql_results/transaction_type_analysis.csv`)

| Type | Category | Volume | Total Amount | Avg Amount | Fraud Count | Fraud Rate | Fraud Exposure |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `CASH_OUT` | Cash Withdrawal | `2,237,500` | `394,412,995,224.49` | `176,273.96` | `4,116` | `0.1840%` | `5,989,202,243.83` |
| `PAYMENT` | Merchant Payment | `2,151,495` | `28,093,371,138.37` | `13,057.60` | `0` | `0.0000%` | `0.00` |
| `CASH_IN` | Cash Deposit | `1,399,284` | `236,367,391,912.46` | `168,920.24` | `0` | `0.0000%` | `0.00` |
| `TRANSFER` | Peer-to-Peer Transfer | `532,909` | `485,291,987,263.17` | `910,647.01` | `4,097` | `0.7688%` | `6,067,213,184.01` |
| `DEBIT` | Account Debit | `41,432` | `227,199,221.28` | `5,483.67` | `0` | `0.0000%` | `0.00` |

---

## 4. Account Activity (`sql/03` & `reports/sql_results/account_activity.csv`)
- **Total Unique Accounts (`accounts`):** `9,073,900`
  - `ORIGIN | CUSTOMER`: `6,351,538`
  - `DESTINATION | MERCHANT`: `2,150,401`
  - `DESTINATION | CUSTOMER`: `570,192`
  - `BOTH | CUSTOMER` (pass-through): `1,769`
- **Distinct Origin Accounts:** `6,353,307` | **Distinct Destination Accounts:** `2,722,362`

---

## 5. High-Value, Time Trends & Suspicious Indicators
- **High-Value (`>= p95`, `518,634.20`):** `318,131` transactions (`reports/sql_results/high_value_transactions.csv` stores top 500).
- **Daily Simulation Trends (`reports/sql_results/daily_transaction_trends.csv`):** Covers Days `1`–`31`. Volume peaks on Day `1` (`574,255` tx) and value peaks on Day `13` (`138,673,068,091.95`); low-volume Days `3` (`1,070` tx, `28.9720%` fraud) and `31` (`272` tx, `272` frauds, `100.0000%` rate) reflect PaySim tail-end simulation mechanics.
- **Investigation Indicators (`reports/sql_results/fraud_investigation_results.csv`):**
  - High-Value `TRANSFER`: `253,793` matches → `1,910` frauds (`0.7526%` precision)
  - High-Value `CASH_OUT`: `43,560` matches → `1,893` frauds (`4.3457%` precision)
  - Empties Origin Balance (`oldbalanceOrg > 0 & newbalanceOrig = 0`): `1,520,581` matches → `8,012` frauds (`0.5269%` precision)
  - Combined Deduplicated Triage Queue (`kpi_15`): `1,357,040` transactions.

---

## 6. SQL Performance Findings (`sql/09_performance_analysis.sql` `EXPLAIN`)
1. **`WHERE isFraud = 1`:** Baseline `IGNORE INDEX` = `type: ALL`, `rows: 6,169,606` → Indexed (`idx_tx_is_fraud`) = `type: ref`, **`rows: 8,213`**.
2. **`WHERE type = 'TRANSFER' AND isFraud = 1`:** Baseline `IGNORE INDEX` = `type: ALL`, `rows: 6,169,606` → Composite (`idx_tx_type_fraud_amount`) = `type: ref`, **`rows: 7,886`**, **`Extra: Using index`** (covering index scan).
3. **`WHERE nameOrig = 'C1231006815'`:** Baseline `IGNORE INDEX` = `type: ALL`, `rows: 6,169,606` → Indexed (`idx_tx_name_orig`) = `type: ref`, **`rows: 1`**.
4. **Join `transactions` ↔ `transaction_analytics`:** `idx_tx_is_fraud` (`8,213` rows) → `eq_ref` on `PRIMARY` (`1` row per match).

---

## 7. Exported Result Files (`reports/sql_results/`)
`fraud_summary.csv`, `transaction_type_analysis.csv`, `daily_transaction_trends.csv`, `account_activity.csv`, `high_value_transactions.csv`, `fraud_kpi_summary.csv`, `fraud_investigation_results.csv`.

## 8. Recommendations & Limitations
Proposed controls remain prioritization triage signals on synthetic PaySim data (`M*` merchant destination balances untracked; `step` is simulated hours).
