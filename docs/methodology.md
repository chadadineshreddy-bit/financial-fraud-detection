# Analytical & Engineering Methodology

## 1. Philosophy

This project is engineered as a **Data Analyst and Data Engineering** portfolio system rather than a machine-learning-only experiment. The core objective is to demonstrate how structured data pipelines, relational SQL modeling, exploratory statistics, spreadsheet auditing, and business intelligence dashboards uncover financial risk and quantify monetary exposure.

---

## 2. Analytical Workflow

### Phase A — Data Profiling & Hygiene (Python)
1. **Schema & Cardinality Audit:** Verify column names, data types, missingness, duplicate rows, and unique account counts.
2. **Range & Domain Checks:** Ensure `amount >= 0`, `step >= 1`, `type` belongs to the 5 valid PaySim categories, and flags are strictly `{0, 1}`.
3. **Balance Integrity Metrics:** Compute expected vs. observed balance changes (`origin_balance_diff`, `dest_balance_diff`) as diagnostic indicators without overwriting raw reported balances.

### Phase B — Relational Modeling & Verification (MySQL 8.0+)
1. **Precision Storage:** Store monetary values using `DECIMAL(18, 2)` instead of floating-point types to avoid rounding drift in financial totals.
2. **Indexing Strategy:** Index `step`, `type`, `isFraud`, `isFlaggedFraud`, `nameOrig`, and `nameDest` to support analytical aggregations and account-level lookups.
3. **Cross-System Reconciliation:** Compare row counts, total transaction volume, and fraud counts between Pandas (`data/processed/`) and MySQL tables before running investigation queries.

### Phase C — Fraud Investigation Framework (SQL & Python)
1. **Channel Risk Decomposition:** Measure transaction volume, monetary value, fraud rate, and fraud exposure (`SUM(amount)` where `isFraud = 1`) across all transaction types.
2. **Alert Effectiveness Analysis:** Evaluate `isFlaggedFraud` against `isFraud` using a confusion-style SQL breakdown (true alerts, missed fraud / false negatives, and false positives) and compute unflagged financial exposure.
3. **Behavioral & Structural Patterns:**
   - Originator account depletion (transactions where `amount` equals or approaches `oldbalanceOrg`, leaving `newbalanceOrig = 0`).
   - High-value `TRANSFER` followed by `CASH_OUT` chaining patterns across `step` intervals.
   - Temporal clustering across hours/days of the simulation.
   - Repeat originator or destination account concentration.

### Phase D — Decision Support (Excel & Power BI)
1. **Excel Auditing:** Build structured reconciliation sheets and pivot summaries to validate KPIs and test business-rule amount thresholds.
2. **Power BI Dashboards:** Publish interactive executive and operational views connected directly to verified MySQL views/tables, enabling drill-downs by transaction type, time window, and risk tier.

---

## 3. Quality & Reproducibility Commitments

- **No Fabricated Numbers:** Reports and dashboards remain unpopulated until real queries run against the PaySim dataset.
- **Automated Testing:** Core cleaning and validation functions in `src/` are covered by unit tests in `tests/`.
- **Single Source of Truth:** KPI definitions (e.g., Fraud Rate, Exposure Value, Detection Capture Rate) are documented once and reconciled across SQL, Python, Excel, and Power BI.
