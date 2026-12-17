# Data Cleaning Report — Phase 3

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Status:** Completed — Verified via [notebooks/02_data_cleaning.ipynb](../notebooks/02_data_cleaning.ipynb) and `data/processed/data_cleaning_summary.csv`

---

## 1. Original Dataset Dimensions
- **Source File:** `data/raw/PS_20174392719_1491204439457_log.csv` (read-only, unmodified)
- **Original Dimensions:** **`6,362,620` rows × `11` columns**

## 2. Data Quality & Business Rule Audit (`data/processed/data_quality_report.csv`)
- Missing values across all columns: **`0`**
- Exact duplicate rows & subset candidate overlaps: **`0`**
- Negative transaction amounts: **`0`**
- Negative account balances (`oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest`): **`0`**
- Zero-value transactions: **`16`** (retained for auditability)
- Unexpected transaction types / invalid `isFraud` / invalid `isFlaggedFraud`: **`0`**
- Balance reconciliation diagnostics (simulation behavior, preserved intact):
  - `inconsistent_origin_balances`: **`3,779,503`**
  - `inconsistent_destination_balances_all`: **`3,315,022`**
  - `inconsistent_destination_balances_non_merchant`: **`1,163,527`**
  - `merchant_destination_accounts`: **`2,151,495`**

## 3. Cleaning Decisions & Governance
1. **Raw Immutability:** `data/raw/PS_20174392719_1491204439457_log.csv` remained strictly read-only.
2. **Missing Value Treatment:** Audited per column via `handle_missing_values()` (`0` missing values; `0` rows dropped; no zero-imputation applied).
3. **Duplicate Handling:** `0` confirmed exact duplicates found or removed (`6,362,620` → `6,362,620`).
4. **Type Standardization:** Standardized `step` (`int32`), monetary columns (`float64`), `isFraud`/`isFlaggedFraud` (`int8`), `type` (`category`), and stripped account IDs (`string`).
5. **Fraud Labels Preserved:** `8,213` simulated fraud rows before cleaning = `8,213` after cleaning.

## 4. Outlier Investigation (`amount`) — Retained
- **Q1:** `13,389.57` | **Median (`p50`):** `74,871.94` | **Q3:** `208,721.48` | **IQR:** `195,331.91`
- **Upper Tukey Fence (`Q3 + 1.5 * IQR`):** `501,719.34`
- **High Outliers Retained:** **`338,078` rows (`5.31%`)**
- **Fraud Rate Inside High Outliers:** **`1.14%`** vs. **`0.0724%`** outside high outliers
- **Percentiles:** `p01 = 449.47`, `p05 = 2,224.10`, `p90 = 365,423.31`, `p95 = 518,634.20`, `p99 = 1,615,979.47`, `p99.9 = 8,956,797.68`, `max = 92,445,516.64`.
- **Decision:** Zero outliers removed (`outliers_removed = False`), preserving high-value fraud and legitimate transfers.

## 5. Feature Engineering Summary (9 New Columns)
1. `transaction_hour_proxy`: `(step - 1) % 24` (`0`–`23` hourly simulation cycle)
2. `transaction_day`: `((step - 1) // 24) + 1` (1-indexed simulation day)
3. `origin_balance_change`: `oldbalanceOrg - newbalanceOrig`
4. `destination_balance_change`: `newbalanceDest - oldbalanceDest`
5. `origin_balance_error`: expected new origin balance minus observed `newbalanceOrig`
6. `destination_balance_error`: expected new destination balance minus observed `newbalanceDest`
7. `is_high_value_transaction`: binary flag (`1` if `amount >= 518,634.1965` (`p95`), flagging **`318,131` rows**)
8. `transaction_category`: readable channel label
9. `fraud_status`: `Fraud` / `Non-Fraud`

## 6. Final Processed Outputs & Charts
- **Rows Removed:** `0` (`6,362,620` rows retained; `Final Dataset Validation Passed: True`)
- **Final Dimensions:** **`6,362,620` rows × `20` columns**
- **Generated CSVs (`data/processed/`):** `cleaned_transactions.csv` (`983,733,769` bytes), `data_quality_report.csv`, `data_cleaning_summary.csv`
- **Generated Charts (`reports/charts/`):** `01_missing_values_before_after.png` through `05_balance_inconsistency_analysis.png`

## 7. Remaining Limitations
- Synthetic PaySim fraud labels (`isFraud`, `isFlaggedFraud`) and untracked `M*` merchant destination balances reflect simulator behavior rather than live bank ledger errors.
