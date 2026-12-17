# Initial Data Findings — Phase 2

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Status:** Completed — Verified via [notebooks/01_data_understanding.ipynb](../notebooks/01_data_understanding.ipynb)

---

## 1. Dataset Availability & Scope
- **Source:** https://www.kaggle.com/datasets/ealaxi/paysim1
- **Staged File:** `data/raw/PS_20174392719_1491204439457_log.csv` (`493,534,783` bytes)
- **Observed Shape:** **`6,362,620` rows × `11` columns**
- **Observed Deep Memory Usage (Optimized Dtypes):** **`1,007.05 MB`**
- **Time Span (`step`):** `1` to `743` simulated hours (`mean = 243.40`, `median = 239.00`)

---

## 2. Fraud Distribution Summary (Calculated Outputs)
- **Total Transactions:** `6,362,620`
- **Simulated Fraudulent Transactions (`isFraud = 1`):** `8,213` (`0.1291%`)
- **Non-Fraudulent Transactions (`isFraud = 0`):** `6,354,407` (`99.8709%`)
- **Legacy Flagged Transactions (`isFlaggedFraud = 1`):** `16` (all in `TRANSFER`, leaving `8,197` simulated frauds unflagged)
- **Total Transaction Value:** `1,144,392,944,759.77`
- **Total Simulated Fraud Exposure (`SUM(amount)` where `isFraud = 1`):** `12,056,415,427.84` (`1.0535%` of total value)
- **Average Transaction Amount:** Overall `179,861.90` | Fraud `1,467,967.30` | Non-Fraud `178,197.04`

---

## 3. Transaction Channel Patterns

| Type | Transactions | Share (%) | Total Amount | Avg Amount | Fraud Count | Fraud Rate (%) | Flagged |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `CASH_OUT` | `2,237,500` | `35.17%` | `394,412,995,224.49` | `176,273.96` | `4,116` | `0.1840%` | `0` |
| `PAYMENT` | `2,151,495` | `33.81%` | `28,093,371,138.37` | `13,057.60` | `0` | `0.0000%` | `0` |
| `CASH_IN` | `1,399,284` | `21.99%` | `236,367,391,912.46` | `168,920.24` | `0` | `0.0000%` | `0` |
| `TRANSFER` | `532,909` | `8.38%` | `485,291,987,263.17` | `910,647.01` | `4,097` | `0.7688%` | `16` |
| `DEBIT` | `41,432` | `0.65%` | `227,199,221.28` | `5,483.67` | `0` | `0.0000%` | `0` |

---

## 4. Data Quality Issues Identified (`src/data_validation.py`)
- **Missing / NULL Values:** `0` across all 11 columns
- **Exact Duplicate Rows:** `0`
- **Negative Amounts / Negative Balances:** `0`
- **Zero-Amount Transactions:** `16`
- **Invalid Transaction Types / Non-Binary Labels:** `0`
- **Balance Reconciliation Diagnostics (Informational Simulation Artifacts):**
  - Originator balance mismatches: `3,779,503`
  - Non-merchant destination balance mismatches: `1,163,527`
  - Merchant (`M*`) destination transactions (untracked balances): `2,151,495`

---

## 5. Initial Suspicious Transaction Indicators Observed
1. **Channel Concentration:** `100%` of simulated fraud (`8,213` events) occurs solely in `TRANSFER` (`4,097`) and `CASH_OUT` (`4,116`).
2. **Severe Ticket-Size Skew:** Average simulated fraud transaction (`1,467,967.30`) is `~8.24x` larger than average non-fraud (`178,197.04`).
3. **Legacy Rule Blind Spot:** `isFlaggedFraud = 1` catches only `16` of `8,213` simulated fraud cases (`0.19%` capture rate).
4. **Generated Charts:** 6 charts saved in `reports/figures/` (`01_transaction_type_distribution.png` through `06_numerical_correlation_heatmap.png`).
