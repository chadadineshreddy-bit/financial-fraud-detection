# Final Business Analysis Report — Financial Fraud Detection & Transaction Intelligence

**Prepared By:** Senior Data Analyst & Business Intelligence Consultant  
**Project:** Financial Fraud Detection & Transaction Intelligence  
**Dataset:** PaySim (`PS_20174392719_1491204439457_log.csv`, Kaggle: `ealaxi/paysim1`)  
**Verification Status:** Phases 1–4 Executed & Verified on `6,362,620` PaySim Records; MySQL (Phases 5–6) & Power BI (Phase 7) Pending Local Desktop Installation

---

## 1. Executive Summary
*(See standalone [executive_summary.md](executive_summary.md).)*  
Python ingestion, validation, cleaning, feature engineering, and exploratory analysis are fully executed on **`6,362,620`** PaySim transactions (`1,144,392,944,759.77` total monetary volume), uncovering **`8,213`** simulated fraud events (**`0.1291%`**) representing **`12,056,415,427.84`** in simulated financial exposure. All SQL scripts (`sql/01`–`10`), Python DB/SQL runners (`src/data_loader.py`, `src/sql_analysis.py`), and Power BI semantic model/DAX designs are complete and ready to execute once MySQL Server 8.0+ and Power BI Desktop are installed locally.

---

## 2. Project Background & Business Problem
Digital payment ecosystems face two operational blind spots:
1. **Static Threshold Blind Spots:** PaySim's legacy control (`isFlaggedFraud = 1`) triggered only **`16`** times across the entire `6.36M`-row log, missing **`8,197`** (`99.81%`) simulated fraud transactions.
2. **Data & Structural Noise:** Untracked merchant (`M*`) recipient balances (`2,151,495` rows) and simulator balance variances (`3,779,503` origin mismatches) can distort naive fraud metrics unless separated by entity role and validated programmatically.

---

## 3. Verification of Previous Phases

| Phase | Status | Verified Deliverables | Pending Local Deliverables |
| :-: | :--- | :--- | :--- |
| **Phase 1** | **Completed** | Repo structure, `.gitignore`, `.env.example`, `LICENSE`, docs | — |
| **Phase 2** | **Completed** | Raw CSV (`6,362,620 x 11`), executed `01_data_understanding.ipynb`, 6 charts (`reports/figures/`), `initial_data_findings.md` | — |
| **Phase 3** | **Completed** | Executed `02_data_cleaning.ipynb`, `cleaned_transactions.csv` (`6,362,620 x 20`), `data_quality_report.csv`, `data_cleaning_summary.csv`, 5 charts (`reports/charts/`) | — |
| **Phase 4** | **Completed** | Executed `03_exploratory_data_analysis.ipynb`, 12 charts (`reports/charts/eda/`), `fraud_pattern_analysis.md` | Optional `04_fraud_pattern_analysis.ipynb` |
| **Phase 5** | **Partially Completed** | `sql/01`–`03`, `database_connection.py`, `data_loader.py`, `docs/database_design.md`, offline/mocked tests | Local MySQL 8.0+ server, `.env`, live load |
| **Phase 6** | **Partially Completed** | `sql/04`–`09` (67 SQL statements), `sql_analysis.py`, docs, mocked tests | Live MySQL query run & `reports/sql_results/*.csv` |
| **Phase 7** | **Partially Completed** | `sql/10_powerbi_data_source.sql`, star schema, 15+ DAX measures, `theme.json`, 3-page guide | Power BI Desktop `.pbix` & `screenshots/powerbi/*.png` |
| **Phase 8** | **Partially Completed** | All 6 reports + 16-slide deck populated with Python-verified metrics | MySQL & Power BI cross-check figures |

---

## 4. Methodology & Data Quality Summary
- **Zero Missing / Duplicate Rows:** `0` nulls, `0` exact duplicates, `0` negative amounts, `16` zero-amount records preserved.
- **Outliers Retained (`analyze_outliers`):** `Q1 = 13,389.57`, `Q3 = 208,721.48`, `IQR = 195,331.91`, upper Tukey fence = `501,719.34`. All **`338,078`** (`5.31%`) high outliers were retained (`1.14%` fraud rate inside outliers vs `0.0724%` outside).
- **9 Engineered Features:** `transaction_hour_proxy`, `transaction_day`, `origin_balance_change`, `destination_balance_change`, `origin_balance_error`, `destination_balance_error`, `is_high_value_transaction` (`p95 = 518,634.20`, flagging `318,131` rows), `transaction_category`, and `fraud_status`.

---

## 5. Consolidated KPI Analysis
*(Full cross-tool table in [final_kpi_report.md](final_kpi_report.md).)*  
Key verified totals: **`6,362,620`** transactions | **`1,144,392,944,759.77`** total value | **`8,213`** frauds (`0.1291%`) | **`12,056,415,427.84`** fraud exposure (`1.0535%` of total value) | **`179,861.90`** overall mean amount | **`1,467,967.30`** fraud mean amount.

---

## 6. Key Business Insights (Evidence-Backed)

1. **Highest-Fraud-Rate Channels (`TRANSFER` & `CASH_OUT` Only)**
   - *Evidence:* `TRANSFER` recorded `4,097` frauds out of `532,909` (`0.7688%` rate); `CASH_OUT` recorded `4,116` frauds out of `2,237,500` (`0.1840%` rate). `PAYMENT`, `CASH_IN`, and `DEBIT` had `0` frauds.
   - *Business Meaning & Action:* Focus transaction monitoring controls exclusively on high-risk transfer and withdrawal corridors rather than adding friction to merchant payments.

2. **Disproportionate Monetary Exposure Concentration**
   - *Evidence:* Simulated fraud represents `0.1291%` of transaction count (`8,213 / 6,362,620`) but `1.0535%` of gross value (`12.06B / 1,144.39B`). `TRANSFER` (`6.07B`) and `CASH_OUT` (`5.99B`) split exposure almost evenly.
   - *Business Meaning & Action:* Prioritize risk queues by dollar-weighted exposure rather than raw event count.

3. **Fraud Ticket Size Skew (~8.24× Larger Mean)**
   - *Evidence:* Mean fraud amount is `1,467,967.30` (median `441,423.44`) vs. non-fraud mean `178,197.04` (median `74,684.72`).
   - *Business Meaning & Action:* Maintain log-scale distributions and percentile tiers (`p95 = 518,634.20`) when calibrating monitoring thresholds.

4. **High-Value Transactions Carry ~15.7× Elevated Fraud Rate**
   - *Evidence:* Inside Tukey high outliers (`> 501,719.34`), fraud rate is `1.14%` vs `0.0724%` outside; `is_high_value_transaction = 1` (`>= p95`, `318,131` rows) captures `3,803` frauds (`1.1954%` precision; `4.3457%` precision inside `CASH_OUT`).
   - *Business Meaning & Action:* Never strip high-value outliers during cleaning; pair `p95` flags with channel filters.

5. **Origin Account Balance Depletion Marks 97.55% of Simulated Frauds**
   - *Evidence:* `8,012` of `8,213` frauds occur when `oldbalanceOrg > 0` drops to `newbalanceOrig = 0` (`1,520,581` total matching rows; `0.5269%` standalone precision). Mean `origin_balance_change` is `1,457,274.97` for fraud vs `-23,141.52` for non-fraud (`r = 0.3625`, strongest linear correlation with `isFraud`).
   - *Business Meaning & Action:* Combine origin-depletion flags with channel and amount filters to cut standalone false positives (`1.51M`).

6. **Same-`(step, amount)` `TRANSFER`→`CASH_OUT` Pairing Yields 98.41% Precision**
   - *Evidence:* Matching `CASH_OUT` rows sharing `(step, amount)` with a `TRANSFER` identified `4,141` rows, of which `4,075` were `isFraud = 1` (**`98.4062%` precision**, only `66` false positives).
   - *Business Meaning & Action:* Surface rapid transfer-then-cash-out chaining patterns for Tier-1 investigation.

7. **Low-Volume Simulation Hours & Days Show Sharp Fraud-Rate Spikes**
   - *Evidence:* Simulation hours `2–5` (`transaction_hour_proxy`) drop to `1,241–3,420` total tx/hr while frauds stay at `274–366`/hr, driving `10.47%–22.30%` hourly fraud rates. Simulation Day `3` (`1,070` tx, `310` frauds) reaches a `28.9720%` rate.
   - *Business Meaning & Action:* Track both absolute fraud count and rate denominators across time windows so low-volume periods are interpreted accurately.

8. **Highest-Volume Channels (`CASH_OUT` & `PAYMENT`) Have Different Risk Profiles**
   - *Evidence:* `CASH_OUT` leads volume (`2,237,500`, `35.17%`) with `4,116` frauds; `PAYMENT` ranks second (`2,151,495`, `33.81%`) with `0` frauds.
   - *Business Meaning & Action:* Avoid applying identical scrutiny to benign merchant payment traffic and high-risk cash withdrawals.

9. **Merchant (`M*`) & Simulator Balance Discrepancies Require Explicit Isolation**
   - *Evidence:* `2,151,495` merchant destinations have untracked balances; `1,163,527` non-merchant rows and `3,779,503` origin rows show balance equation mismatches (`>0.01`). Standalone non-merchant balance inconsistency matches `4,341,229` rows (`0.1073%` precision).
   - *Business Meaning & Action:* Exclude `M*` accounts from destination balance rules and avoid relying on balance discrepancies in isolation.

10. **Legacy Alert Rule Misses 99.81% of Simulated Fraud**
    - *Evidence:* `isFlaggedFraud = 1` triggered only `16` times (all `TRANSFER`), leaving `8,197` simulated fraud cases unflagged (`0.19%` capture rate).
    - *Business Meaning & Action:* Replace or supplement static legacy cutoffs with multi-signal SQL and Power BI monitoring queues.

---

## 7. Fraud Risk Indicators Evaluation
*(Indicators are investigative triage signals, NOT proof of fraud.)*

| Indicator | Rule Definition | Matches | Fraud Matches | Precision | Key Limitation |
| :--- | :--- | ---: | ---: | ---: | :--- |
| **High-Value Tx (`p95`)** | `amount >= 518,634.20` | `318,131` | `3,803` | `1.1954%` | `314,328` legitimate large transactions trigger false positives |
| **Large `TRANSFER`** | `TRANSFER` & `amount >= p95` | `253,793` | `1,910` | `0.7526%` | Legitimate large P2P transfers dominate volume |
| **Large `CASH_OUT`** | `CASH_OUT` & `amount >= p95` | `43,560` | `1,893` | `4.3457%` | Misses smaller cash-out fraud (`2,223` frauds `< p95`) |
| **Origin Emptied** | `oldbalanceOrg > 0 & newbalanceOrig = 0` | `1,520,581` | `8,012` | `0.5269%` | Legitimate account drains create `1.51M` false positives |
| **Unusual Origin Increase** | `type <> 'CASH_IN' & origin_balance_change < 0` | `2` | `0` | `0.0000%` | Extremely rare (`2` rows); not a fraud driver in PaySim |
| **Repeat Account Activity** | `nameOrig` or `nameDest` count `> 1` | `4,106,555` | `5,548` | `0.1351%` | Legitimate repeat recipients (`459,658` dest IDs) dilute precision |
| **Same-`(step, amount)` Pair** | `CASH_OUT` matching `TRANSFER` `(step, amount)` | `4,141` | `4,075` | `98.4062%` | Structural PaySim pattern; unrelated coincidences matched `66` times |
| **Balance Inconsistency** | `>0.01` error (non-merchant dest) | `4,341,229` | `4,659` | `0.1073%` | Simulator concurrency causes widespread legitimate mismatches |
| **Legacy `isFlaggedFraud`** | `isFlaggedFraud = 1` | `16` | `16` | `100.0000%` | Misses `8,197` (`99.81%`) simulated frauds |

---

## 8. Business Recommendations, 9. Limitations & 10. Conclusion
- **Recommendations:** See [business_recommendations.md](business_recommendations.md) (10 prioritized proposed controls—not measured savings).
- **Limitations:** Synthetic PaySim dataset, simulated `isFraud` labels, hourly `step` offsets rather than calendar dates, untracked `M*` balances, and local MySQL/Power BI execution pending desktop installation.
- **Conclusion:** See [project_conclusion.md](project_conclusion.md).
