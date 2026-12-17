# Excel Analytical Workbooks

This folder contains the verified Microsoft Excel workbook generated directly from the Phase 3 Python audit and Phase 6 MySQL analytical exports (`reports/sql_results/`).

## Completed Deliverable
- **[financial_fraud_analytics.xlsx](financial_fraud_analytics.xlsx)** — 5-sheet formatted analytical & reconciliation workbook (`openpyxl`):
  1. `Executive_KPI_Summary` — All verified headline KPIs with dynamic Excel rate formulas (`Fraud Rate %`, `Fraud Value Share %`).
  2. `Channel_Risk_Analysis` — Channel volume, value, average ticket, fraud count, fraud rate, and exposure across all 5 PaySim types with `SUM` total row.
  3. `Investigation_Signals` — Matching transactions, actual fraud matches, computed false positives, and precision % for core triage rules.
  4. `Daily_Trends` — 31-day simulation throughput, monetary volume, fraud counts, and exposure.
  5. `Data_Quality_Audit` — Reconciled Python/MySQL cleaning and data quality metrics (`6,362,620` rows, `0` nulls, `0` duplicates).
