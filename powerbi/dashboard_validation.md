# Power BI vs. MySQL Data Validation & Quality Checklist

**MySQL Baseline Status:** **Verified (`vw_pbi_kpi_reconciliation` & `sql/08_kpi_analysis.sql` executed on MySQL 8.4.9).**  
**Power BI Desktop Status:** Power BI Desktop (`2.161.732.0`) is installed; interactive `.pbix` creation and refresh remain pending manual GUI build.

---

## 1. KPI Reconciliation Table (Task 9)

Compare Power BI DAX cards (once `.pbix` is built and refreshed against `financial_fraud_db`) directly against these exact MySQL baselines:

| Metric | MySQL Baseline (`vw_pbi_kpi_reconciliation`) | Power BI DAX Result | Variance | Status |
| :--- | ---: | :--- | :--- | :--- |
| Total Transaction Count | **`6,362,620`** | *Pending `.pbix` build* | — | Ready for BI check |
| Fraud Transaction Count | **`8,213`** | *Pending `.pbix` build* | — | Ready for BI check |
| Fraud Rate (%) | **`0.1291%`** | *Pending `.pbix` build* | — | Ready for BI check |
| Total Transaction Value | **`1,144,392,944,759.77`** | *Pending `.pbix` build* | — | Ready for BI check |
| Total Fraudulent Value | **`12,056,415,427.84`** | *Pending `.pbix` build* | — | Ready for BI check |
| High-Value Transaction Count | **`318,131`** | *Pending `.pbix` build* | — | Ready for BI check |
| Flagged Transaction Count | **`16`** | *Pending `.pbix` build* | — | Ready for BI check |
| Suspicious Transaction Count | **`1,357,040`** | *Pending `.pbix` build* | — | Ready for BI check |
| Total Origin Accounts | **`6,353,307`** | *Pending `.pbix` build* | — | Ready for BI check |
| Total Destination Accounts | **`2,722,362`** | *Pending `.pbix` build* | — | Ready for BI check |

### Channel Reconciliation (`vw_channel_risk_summary`)
- `CASH_OUT`: `2,237,500` tx | `394,412,995,224.49` | `4,116` frauds (`0.1840%`)
- `PAYMENT`: `2,151,495` tx | `28,093,371,138.37` | `0` frauds (`0.0000%`)
- `CASH_IN`: `1,399,284` tx | `236,367,391,912.46` | `0` frauds (`0.0000%`)
- `TRANSFER`: `532,909` tx | `485,291,987,263.17` | `4,097` frauds (`0.7688%`)
- `DEBIT`: `41,432` tx | `227,199,221.28` | `0` frauds (`0.0000%`)

---

## 2. Quality & UX Verification Checklist (Task 11)

- [ ] Connect Power BI Desktop (`2.161.732.0`) to `127.0.0.1:3306` / `financial_fraud_db`
- [ ] Load `vw_pbi_transactions_fact`, `vw_pbi_accounts_dim`, `vw_pbi_simulation_time_dim`, and `DAX_Measures`
- [ ] Verify `1 : *` single-direction relationships (`Dim_SimulationTime`, `Dim_Accounts`)
- [ ] Confirm all 15 DAX measures match the MySQL baseline column above (`Variance = 0`)
- [ ] Verify slicers, cross-filtering, number formatting, and Page 2 conditional formatting
- [ ] Save `.pbix` in `powerbi/` and export genuine screenshots to `screenshots/powerbi/`
