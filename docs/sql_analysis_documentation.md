# SQL Analysis Documentation — Phase 6

**Project:** Financial Fraud Detection & Transaction Intelligence  
**Target Database:** `financial_fraud_db` (MySQL 8.0+)  
**Execution Status:** *Pending local MySQL provisioning, `.env` configuration, and Phase 5 data load.*

---

## 1. Script Inventory

| File | Scope | Query Count | Key SQL Concepts |
| :--- | :--- | :-: | :--- |
| [04_basic_analysis.sql](../sql/04_basic_analysis.sql) | Task 1 verification (3) + Task 2 basic exploration (10) | 13 | `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`, `GROUP BY`, `information_schema` |
| [05_advanced_analysis.sql](../sql/05_advanced_analysis.sql) | Task 3 intermediate (10) + Task 4 advanced MySQL 8.0 (11) | 21 | `HAVING`, `CASE WHEN`, `INNER JOIN`, `LEFT JOIN`, subqueries, multi-CTEs, `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `LAG()`, `LEAD()`, `SUM() OVER()`, `AVG() OVER()`, `PARTITION BY` |
| [06_business_insights.sql](../sql/06_business_insights.sql) | 3 analytical views + 3 executive queries | 6 | `CREATE OR REPLACE VIEW`, conditional aggregation, exposure-share formulas |
| [07_fraud_investigation.sql](../sql/07_fraud_investigation.sql) | Task 5 targeted fraud investigation patterns | 10 | Multi-table joins, role filtering (`account_role = 'BOTH'`), balance discrepancy filters, precision calculations |
| [08_kpi_analysis.sql](../sql/08_kpi_analysis.sql) | Task 6 standardized business KPIs (15 KPIs) | 3 | Single-pass KPI aggregation without double-counting, `NULLIF` safe division |
| [09_performance_analysis.sql](../sql/09_performance_analysis.sql) | Task 7 `EXPLAIN` plan comparison | 7 | `EXPLAIN`, `IGNORE INDEX` controlled baseline vs. composite & single-column indexes |

---

## 2. Major Query Reference

### Query Group 1 — Basic Exploration & Verification (`sql/04_basic_analysis.sql`)
- **Business Question:** Are `transactions`, `transaction_analytics`, and `accounts` populated with valid constraints, and what are the baseline volumes, amounts, and channel counts?
- **SQL Concepts:** `information_schema.TABLE_CONSTRAINTS`, `WHERE`, `ORDER BY`, `GROUP BY`, aggregate functions.
- **Query Explanation:** Verifies schema integrity first, previews recent/fraud/high-amount slices safely with `LIMIT 100`, and computes full-table volume, value, average, min, max, and channel breakdown.
- **Actual Result Summary:** *Pending MySQL execution.*
- **Business Interpretation:** Establishes baseline throughput and ensures no downstream KPI uses unverified tables.

### Query Group 2 — Intermediate & MySQL 8.0 Window Analytics (`sql/05_advanced_analysis.sql`)
- **Business Question:** Which channels drive volume vs. fraud rate? How do daily cumulative values evolve? Which accounts exhibit repeated or multi-fraud behavior? How do suspicious patterns rank by precision and exposure?
- **SQL Concepts:** Multi-stage `WITH` CTEs, `INNER JOIN`, `LEFT JOIN`, `HAVING`, `UNION ALL`, `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `SUM() OVER()`, `AVG() OVER (PARTITION BY type)`, `LAG()`, `LEAD()`.
- **Query Explanation:** Joins `transactions` with `transaction_analytics` and `accounts` to calculate cumulative daily exposure, rank accounts across combined origin/destination activity, compare individual transaction amounts against channel averages, track step-to-step repeat account intervals (`LAG`/`LEAD`), and rank candidate fraud signals.
- **Actual Result Summary:** *Pending MySQL execution.*
- **Business Interpretation:** Separates high-volume channels (e.g., payments) from high-risk channels and quantifies where static flags (`isFlaggedFraud`) miss exposure.

### Query Group 3 — Executive Views (`sql/06_business_insights.sql`)
- **Business Question:** What single-source-of-truth views can feed Power BI dashboards and CSV exports?
- **SQL Concepts:** `CREATE OR REPLACE VIEW`, conditional aggregation, `NULLIF` guards.
- **Query Explanation:** Materializes logical views (`vw_executive_fraud_summary`, `vw_channel_risk_summary`, `vw_daily_fraud_trends`) so BI tools and analysts consume identical KPI definitions.
- **Actual Result Summary:** *Pending MySQL execution.*
- **Business Interpretation:** Prevents metric drift between SQL, Python, Excel, and Power BI.

### Query Group 4 — Targeted Fraud Investigation (`sql/07_fraud_investigation.sql`)
- **Business Question:** How frequently do high-value transfers, high-value cash-outs, origin-emptying transactions, repeat originators, fan-in transfer recipients, unusual balance changes, high-value balance inconsistencies, hourly/daily spikes, and pass-through (`BOTH`) accounts align with `isFraud = 1`?
- **SQL Concepts:** Multi-condition `WHERE`, `GROUP BY ... HAVING`, `JOIN` across `transactions`, `transaction_analytics`, and `accounts`.
- **Query Explanation:** Quantifies matching transaction counts, actual `isFraud = 1` overlap, precision (`actual_fraud / matching * 100`), and exposure value, while distinguishing merchant (`M*`) untracked balances from non-merchant discrepancies.
- **Actual Result Summary:** *Pending MySQL execution.*
- **Business Interpretation:** Evaluates investigation signals as prioritization heuristics—never proof of fraud—highlighting false-positive trade-offs.

### Query Group 5 — Business KPI Suite (`sql/08_kpi_analysis.sql`)
- **Business Question:** What are the exact values for all 15 executive and operational KPIs?
- **SQL Concepts:** Single-pass conditional aggregation across `transactions` 1:1 joined with `transaction_analytics`.
- **Query Explanation:** Computes KPIs 1–10 and KPI 15 in one scan without row multiplication, plus channel KPIs (11–12) and daily trend KPIs (13–14).
- **Actual Result Summary:** *Pending MySQL execution.*
- **Business Interpretation:** Reconciles directly with Phase 4 Python KPIs.

### Query Group 6 — Index & Execution Plan Analysis (`sql/09_performance_analysis.sql`)
- **Business Question:** How do MySQL execution plans change with single-column and composite indexes compared to full table scans?
- **SQL Concepts:** `EXPLAIN`, `IGNORE INDEX(...)` controlled baseline comparison.
- **Query Explanation:** Compares `type`, `possible_keys`, `key`, `rows`, and `Extra` fields between indexed queries and `IGNORE INDEX` baselines.
- **Actual Result Summary:** *Pending MySQL execution.*
- **Business Interpretation:** Validates whether covering indexes (`idx_tx_type_fraud_amount`, `idx_tx_step_fraud`) eliminate full table scans while noting write/storage overhead of maintaining indexes.
