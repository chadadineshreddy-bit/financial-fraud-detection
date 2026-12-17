# Final KPI Report — Financial Fraud Detection & Transaction Intelligence

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Status:** Python & MySQL 8.4.9 KPIs Verified & Reconciled (`100%` Match) — **Power BI `.pbix` GUI Build Pending**

> **Verification Note:**  
> All values below were computed on `data/processed/cleaned_transactions.csv` (`6,362,620` rows) in `notebooks/03_exploratory_data_analysis.ipynb` **and reconciled 100%** against `financial_fraud_db` (`sql/08_kpi_analysis.sql`, `vw_pbi_kpi_reconciliation`, and `reports/sql_results/fraud_kpi_summary.csv`). Power BI Desktop (`2.161.732.0`) is installed; interactive `.pbix` creation remains pending manual GUI steps.

---

## 1. Consolidated Business KPI Matrix

| # | KPI Name | Definition | Calculation Method (SQL / Python / DAX) | Python & MySQL Verified Result | Power BI Status |
| :-: | :--- | :--- | :--- | ---: | :--- |
| 1 | **Total Transactions** | Total count of validated transaction records | SQL: `COUNT(*)` / Python: `len(df)` / DAX: `COUNTROWS(Fact_Transactions)` | **`6,362,620`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 2 | **Total Transaction Value** | Gross monetary throughput across all transactions | SQL: `SUM(amount)` / Python: `df["amount"].sum()` / DAX: `SUM(Fact_Transactions[amount])` | **`1,144,392,944,759.77`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 3 | **Total Fraud-Labelled Transactions** | Count of records with PaySim simulated fraud (`isFraud = 1`) | SQL: `SUM(isFraud)` / Python: `(df["isFraud"]==1).sum()` / DAX: `CALCULATE(COUNTROWS(...), isFraud=1)` | **`8,213`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 4 | **Fraud Rate (%)** | Share of total transactions labelled simulated fraud | SQL: `SUM(isFraud)*100.0/COUNT(*)` / DAX: `DIVIDE([Fraud Transactions],[Total Transactions],0)` | **`0.1291%`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 5 | **Total Fraud-Labelled Transaction Value** | Gross simulated exposure across `isFraud = 1` records (`1.0535%` of total value) | SQL: `SUM(CASE WHEN isFraud=1 THEN amount ELSE 0 END)` / DAX: `CALCULATE(SUM(...), isFraud=1)` | **`12,056,415,427.84`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 6 | **Average Transaction Amount** | Mean ticket size across all transactions (Fraud mean: `1,467,967.30`; Non-fraud: `178,197.04`) | SQL: `AVG(amount)` / Python: `df["amount"].mean()` / DAX: `AVERAGE(Fact_Transactions[amount])` | **`179,861.90`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 7 | **Fraud Rate by Transaction Type** | Simulated fraud percentage per channel | `GROUP BY type` | `TRANSFER`: **`0.7688%`**<br>`CASH_OUT`: **`0.1840%`**<br>`PAYMENT`/`CASH_IN`/`DEBIT`: **`0.0000%`** | Ready (`vw_channel_risk_summary`) |
| 8 | **Fraud Amount by Transaction Type** | Simulated fraud exposure per channel | `SUM(amount WHERE isFraud=1) GROUP BY type` | `TRANSFER`: **`6,067,213,184.01`**<br>`CASH_OUT`: **`5,989,202,243.83`**<br>Others: **`0.00`** | Ready (`vw_channel_risk_summary`) |
| 9 | **High-Value Transaction Count** | Transactions `>= p95` (`518,634.20`) | `SUM(is_high_value_transaction)` | **`318,131`** (`3,803` frauds) | Ready (`vw_pbi_kpi_reconciliation`) |
| 10 | **Flagged Transaction Count** | Transactions flagged by legacy `isFlaggedFraud = 1` | `SUM(isFlaggedFraud)` | **`16`** (all `TRANSFER`; `8,197` missed) | Ready (`vw_pbi_kpi_reconciliation`) |
| 11 | **Transactions with Suspicious Balance Patterns** | Origin emptied (`oldbalanceOrg > 0 & newbalanceOrig = 0`) / Non-merchant balance mismatch / Triage queue | Python `03_eda` Sec. 7–9 & `vw_pbi_transactions_fact` | Origin emptied: **`1,520,581`** (`8,012` frauds)<br>Non-merchant mismatch: **`1,163,527`**<br>Combined triage queue: **`1,357,040`** | Ready (`vw_pbi_kpi_reconciliation`) |
| 12 | **Transaction Volume by Transaction Type** | Count of transactions per PaySim channel | `COUNT(*) GROUP BY type` | `CASH_OUT`: **`2,237,500`**<br>`PAYMENT`: **`2,151,495`**<br>`CASH_IN`: **`1,399,284`**<br>`TRANSFER`: **`532,909`**<br>`DEBIT`: **`41,432`** | Ready (`vw_channel_risk_summary`) |
| 13 | **Transaction Trends Across Simulated Time** | Volume & fraud across `transaction_hour_proxy` (`0–23`) and `transaction_day` (`1–31`) | `GROUP BY transaction_hour_proxy` / `transaction_day` | Peak hourly fraud rate: Hour `4` (**`22.3035%`**)<br>Peak day volume: Day `1` (**`574,255`**)<br>Day `31` tail: **`272`/`272`** (**`100.0000%`**) | Ready (`vw_daily_fraud_trends`) |
