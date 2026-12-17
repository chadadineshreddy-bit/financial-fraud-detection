# Fraud Pattern Analysis & Exploratory Data Insights — Phase 4

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Status:** Completed — Verified via [notebooks/03_exploratory_data_analysis.ipynb](../notebooks/03_exploratory_data_analysis.ipynb)

---

## 1. Executive Summary
Analysis of all **`6,362,620`** cleaned PaySim transactions (gross value **`1,144,392,944,759.77`**) reveals **`8,213`** simulated fraudulent events (**`0.1291%`** fraud rate) representing **`12,056,415,427.84`** in simulated financial exposure (**`1.0535%`** of total monetary throughput). Every single simulated fraud event occurs exclusively within **`CASH_OUT`** (`4,116`) and **`TRANSFER`** (`4,097`), while the legacy alert flag (`isFlaggedFraud = 1`) captures only **`16`** transactions (**`0.19%`** of fraud events).

---

## 2. Transaction Overview
- **Total Transactions:** `6,362,620`
- **Total Transaction Value:** `1,144,392,944,759.77`
- **Average Transaction Amount:** `179,861.90` | **Median:** `74,871.94` | **Min:** `0.00` | **Max:** `92,445,516.64`

## 3. Fraud Distribution
- **Total Fraud Transactions (`isFraud = 1`):** `8,213` (`0.1291%`)
- **Total Non-Fraud Transactions (`isFraud = 0`):** `6,354,407` (`99.8709%`)
- **Total Fraudulent Transaction Value:** `12,056,415,427.84`

## 4. Transaction Type Findings

| Channel | Volume | Share (%) | Total Amount | Avg Amount | Fraud Count | Fraud Rate (%) | Fraud Exposure |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `CASH_OUT` | `2,237,500` | `35.17%` | `394,412,995,224.49` | `176,273.96` | `4,116` | `0.1840%` | `5,989,202,243.83` |
| `PAYMENT` | `2,151,495` | `33.81%` | `28,093,371,138.37` | `13,057.60` | `0` | `0.0000%` | `0.00` |
| `CASH_IN` | `1,399,284` | `21.99%` | `236,367,391,912.46` | `168,920.24` | `0` | `0.0000%` | `0.00` |
| `TRANSFER` | `532,909` | `8.38%` | `485,291,987,263.17` | `910,647.01` | `4,097` | `0.7688%` | `6,067,213,184.01` |
| `DEBIT` | `41,432` | `0.65%` | `227,199,221.28` | `5,483.67` | `0` | `0.0000%` | `0.00` |

## 5. Transaction Amount Findings
- **Simulated Fraud (`8,213` rows):** Mean = `1,467,967.30`, Median = `441,423.44`, Std = `2,404,252.95`, Min = `0.00`, Max = `10,000,000.00`.
- **Non-Fraud (`6,354,407` rows):** Mean = `178,197.04`, Median = `74,684.72`, Std = `596,236.98`, Min = `0.01`, Max = `92,445,516.64`.
- **High-Value `p95` Cutoff (`>= 518,634.20`):** `318,131` transactions (`3,803` simulated frauds).

## 6. Time-Based Findings (`step` = 1 Simulated Hour)
- **Hourly Proxy (`0–23`):** Fraud count stays relatively steady (~`274–375` frauds/hour), whereas legitimate volume drops sharply during simulation hours `2–5` (`1,241–3,420` total tx/hr), producing elevated hourly fraud rates of `10.47%–22.30%` (peak `22.3035%` at hour proxy `4`).
- **Simulation Days:** Day 1 (`574,255` tx, `271` frauds, `0.0472%`) and Day 2 (`455,238` tx, `309` frauds, `0.0679%`) show high volume, while low-volume Day 3 (`1,070` tx, `310` frauds) spikes to `28.9720%` rate.
- *(Disclaimer: `step` represents simulated elapsed hours, not real-world calendar timestamps.)*

## 7. Account Balance Findings
- **Mean Origin Balances:** Fraudulent `oldbalanceOrg` (`1,649,667.61`) drops sharply to `newbalanceOrig` (`192,392.63`; mean `origin_balance_change = 1,457,274.97`), compared with non-fraud `oldbalanceOrg` (`832,828.71`) vs `newbalanceOrig` (`855,970.23`).
- **Origin Account Depletion:** `1,520,581` transactions empty a non-zero origin balance (`oldbalanceOrg > 0 & newbalanceOrig == 0`), capturing **`8,012`** of all `8,213` frauds (`97.55%` recall).
- **Merchant Limitation:** `2,151,495` transactions target `M*` merchant accounts where PaySim does not track destination balances.

## 8. Suspicious Pattern Findings (Investigation Signals — Not Proof of Fraud)

| Indicator Rule | Matching Tx | Actual Fraud Matches | False Positives | Precision (%) |
| :--- | ---: | ---: | ---: | ---: |
| 1. High-value transactions (`amount >= p95`) | `318,131` | `3,803` | `314,328` | `1.1954%` |
| 2. Large transfers (`TRANSFER` & high-value) | `253,793` | `1,910` | `251,883` | `0.7526%` |
| 3. Large cash withdrawals (`CASH_OUT` & high-value) | `43,560` | `1,893` | `41,667` | `4.3457%` |
| 4. Empties origin account (`old > 0 & new == 0`) | `1,520,581` | `8,012` | `1,512,569` | `0.5269%` |
| 5. Unusual balance change (non-`CASH_IN` origin increase) | `2` | `0` | `2` | `0.0000%` |
| 6. Repeated transactions involving same account | `4,106,555` | `5,548` | `4,101,007` | `0.1351%` |
| 7. Same-`(step, amount)` `TRANSFER`/`CASH_OUT` pairing | `4,141` | `4,075` | `66` | `98.4062%` |
| 8. Inconsistent balance movements (`> 0.01`, non-merchant) | `4,341,229` | `4,659` | `4,336,570` | `0.1073%` |

## 9. Account Behavior Findings (Synthetic IDs)
- **Repeated Origin Accounts (`tx > 1`):** `9,298` (`0` origin accounts with `> 1` fraud)
- **Repeated Destination Accounts (`tx > 1`):** `459,658` (`44` destination accounts with `> 1` fraud)
- **Highest-Value Destination Account:** `C439737079` (`18` tx, `357,440,831.44` total value, `0` frauds).

## 10. Key Business KPIs

| KPI | Formula | Calculated Value | Business Meaning |
| :--- | :--- | ---: | :--- |
| 1. Total Transactions | `COUNT(*)` | `6,362,620` | Overall transaction throughput processed |
| 2. Total Transaction Value | `SUM(amount)` | `1,144,392,944,759.77` | Gross monetary volume without double-counting |
| 3. Fraud Transaction Count | `SUM(isFraud)` | `8,213` | Total simulated fraud events |
| 4. Fraud Transaction Rate | `SUM(isFraud) / COUNT(*) * 100` | `0.1291%` | Proportion of simulated fraud |
| 5. Total Fraudulent Transaction Value | `SUM(amount WHERE isFraud=1)` | `12,056,415,427.84` | Total simulated financial exposure |
| 6. Average Transaction Value | `AVG(amount)` | `179,861.90` | Overall mean ticket size |
| 7. Average Fraudulent Transaction Value | `AVG(amount WHERE isFraud=1)` | `1,467,967.30` | Mean exposure per fraud event |
| 8. High-Value Transaction Count | `SUM(is_high_value_transaction)` | `318,131` | Transactions >= 95th percentile (`518,634.20`) |
| 9. Flagged Fraud Count | `SUM(isFlaggedFraud)` | `16` | Legacy threshold alerts triggered |
| 10. Suspicious Transaction Count | Deduplicated multi-rule triage count | `1,357,040` | Candidate queue for analyst review |

## 11. Correlation & Key Discoveries
- Highest linear correlation with `isFraud`: `origin_balance_change` (`r = 0.3625`), followed by `amount` (`0.0767`), `destination_balance_error` (`0.0657`), and `isFlaggedFraud` (`0.0441`). (Correlation reflects linear co-movement, not causation.)
- **Generated Visualizations:** All 12 charts saved in `reports/charts/eda/` (`01_transaction_volume_distribution.png` through `12_top_accounts_transaction_activity.png`).

## 12. Business Recommendations & 13. Limitations
*(See consolidated recommendations in [business_recommendations.md](business_recommendations.md). Synthetic PaySim labels, synthetic IDs, untracked `M*` balances, and hourly simulation steps limit direct production generalization.)*
