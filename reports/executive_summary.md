# Executive Summary — Financial Fraud Detection & Transaction Intelligence

## Project Objective
Build a transparent, end-to-end financial transaction analytics and fraud intelligence system using **Python, MySQL 8.0+, SQL, Excel, and Power BI** to audit transaction quality, measure simulated fraud exposure, evaluate rule-based alert coverage, and deliver executive-ready monitoring dashboards.

## Dataset Overview
Analyzed the publicly available **PaySim** dataset (*Synthetic Financial Datasets for Fraud Detection* on Kaggle: `PS_20174392719_1491204439457_log.csv`), containing **`6,362,620`** simulated mobile-money transactions across five channels (`CASH_OUT`, `PAYMENT`, `CASH_IN`, `TRANSFER`, `DEBIT`) with gross value **`1,144,392,944,759.77`**.

## Key Empirical Findings (Verified in Python Phases 2–4)
1. **Severe Class Imbalance vs. Disproportionate Value Exposure:** Only **`8,213`** transactions (**`0.1291%`**) carry the simulated `isFraud = 1` label, yet they account for **`12,056,415,427.84`** in monetary exposure (**`1.0535%`** of total value). Average fraud ticket size (**`1,467,967.30`**) is **~8.24×** larger than non-fraud (**`178,197.04`**).
2. **100% Channel Concentration:** All `8,213` simulated frauds occur exclusively in **`TRANSFER`** (`4,097` frauds; `0.7688%` rate; `6,067,213,184.01` exposure) and **`CASH_OUT`** (`4,116` frauds; `0.1840%` rate; `5,989,202,243.83` exposure). `PAYMENT`, `CASH_IN`, and `DEBIT` recorded `0` simulated frauds.
3. **Massive Legacy Alert Gap:** PaySim's legacy rule (`isFlaggedFraud = 1`) flagged only **`16`** transactions (all inside `TRANSFER`), missing **`8,197`** of `8,213` (`99.81%`) simulated fraud events.
4. **High-Signal Investigation Indicators:** **`8,012`** of `8,213` simulated frauds (**`97.55%`**) drained a non-zero origin account to `0`, and a same-`(step, amount)` `TRANSFER`/`CASH_OUT` pairing signal captured **`4,075`** frauds out of `4,141` matches (**`98.41%`** precision; `66` false positives).

## Remaining Local Setup (MySQL & Power BI)
Python phases (Phases 1–4, 23 generated charts, `cleaned_transactions.csv`) and offline unit tests (`30 passed, 2 skipped`) are complete. Local **MySQL Server 8.0+** provisioning (`financial_fraud_db`) and **Power BI Desktop** `.pbix` / screenshot capture remain pending installation of those two desktop tools.

## Main Recommendations & Limitations
Proposed improvements include multi-signal `TRANSFER`/`CASH_OUT` triage queues, origin-depletion alerts, `p95` (`518,634.20`) dynamic thresholding, merchant (`M*`) balance separation, and automated pre-BI reconciliation gates. All findings reflect synthetic simulation data—not real customer logs or measured production savings.
