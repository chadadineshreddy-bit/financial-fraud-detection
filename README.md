# Financial Fraud Detection & Transaction Intelligence

An end-to-end **Data Analyst, Data Engineering, MySQL, and Business Intelligence** portfolio project built with **Python, MySQL 8.0+, SQL, Excel, and Power BI** to validate banking transaction logs, investigate simulated fraud patterns, quantify financial exposure, and deliver executive fraud monitoring dashboards.

> **Project Transparency Notice:**  
> Phases 1–6, 8, and 9 are **fully executed** on the `6,362,620`-row PaySim dataset (`cleaned_transactions.csv`, **23 generated visualization PNGs**, MySQL `8.4.9` `financial_fraud_db` with `9,073,900` accounts and **100% CSV-to-MySQL reconciliation**, plus **7 exported SQL result CSVs**). **Power BI Desktop (`2.161.732.0`)** is installed and curated SQL views (`sql/10_powerbi_data_source.sql`) are ready; interactive `.pbix` dashboard creation and `screenshots/powerbi/` captures remain pending manual GUI authoring.

---

## 1. Project Overview

Financial institutions process high-volume payment streams where fraudulent transfers and cash-outs generate disproportionate financial exposure. This project demonstrates a complete, auditable analytics workflow—from raw CSV validation and modular Python preprocessing to an indexed MySQL 8.0+ relational warehouse, 67 analytical SQL statements, and a 3-page interactive Power BI dashboard.

---

## 2. Business Problem

1. **Legacy Rule Blind Spots:** Static threshold flags (`isFlaggedFraud` in PaySim) capture only extreme outliers, leaving lower-value or multi-step fraudulent transfers and cash-outs unflagged.
2. **Data & Visibility Silos:** Without automated quality gates, balance reconciliation rules (accounting for merchant vs. customer behavior), and unified SQL/BI KPI definitions, analysts cannot reliably separate high-risk activity from benign volume.

---

## 3. Project Objectives

- Build reusable, unit-tested **Python** validation and cleaning pipelines (`src/data_validation.py`, `src/data_cleaning.py`) preserving raw data and fraud labels.
- Engineer an indexed **MySQL 8.0+** schema (`financial_fraud_db`) with idempotent batch loading and CSV-to-database parity checks (`src/data_loader.py`).
- Author **SQL analytics** covering basic exploration, MySQL 8.0 CTEs/window functions, 10 fraud investigations, 15 business KPIs, and `EXPLAIN` index comparisons.
- Design a **Power BI** star-schema semantic model with 15+ DAX measures, a custom dark-navy theme, and a 3-page executive/investigation dashboard.
- Translate findings into structured business insights, risk-indicator evaluations, and prioritized monitoring recommendations.

---

## 4. Dataset Information & Source

- **Preferred Dataset:** PaySim — *Synthetic Financial Datasets for Fraud Detection*
- **Kaggle Source:** https://www.kaggle.com/datasets/ealaxi/paysim1
- **Expected Raw Filename:** `PS_20174392719_1491204439457_log.csv` (placed in `data/raw/`)

> **Synthetic Data Disclosure:**  
> PaySim is a **synthetic/simulated** mobile-money dataset generated via agent-based simulation. `isFraud` and `isFlaggedFraud` represent **simulated fraud scenarios**, `step` represents simulation hours (not real calendar dates), and `nameOrig`/`nameDest` are synthetic account IDs.

**Core Fields:** `step`, `type` (`CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, `TRANSFER`), `amount`, `nameOrig`, `oldbalanceOrg`, `newbalanceOrig`, `nameDest`, `oldbalanceDest`, `newbalanceDest`, `isFraud`, `isFlaggedFraud`.

---

## 5. Technology Stack

| Layer | Tools & Libraries |
| :--- | :--- |
| **Data Processing & EDA** | Python 3.11+, Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook |
| **Database & SQL** | MySQL 8.0+, SQL (Views, Multi-CTEs, Window Functions, `EXPLAIN`), SQLAlchemy, `mysql-connector-python`, `python-dotenv` |
| **BI & Spreadsheets** | Power BI Desktop (Power Query M, DAX), Microsoft Excel (`openpyxl`) |
| **Quality & Version Control** | `unittest` / `pytest`, Git, GitHub |

---

## 6. Project Architecture

```text
data/raw/PS_20174392719_1491204439457_log.csv  (Immutable Raw Input)
   │
   ▼  Python Profiling, Validation & Cleaning (src/ + notebooks/01–02)
data/processed/cleaned_transactions.csv         (11 Original + 9 Engineered Features)
   │
   ├──► Python EDA & Fraud Pattern Investigation (notebooks/03 + reports/charts/eda/)
   │
   ▼  Chunked Transactional ETL (src/data_loader.py + sql/01–03)
MySQL 8.0+: financial_fraud_db (accounts, transactions, transaction_analytics, etl_load_log)
   │
   ├──► Advanced SQL Analytics & CSV Exports (sql/04–09 + src/sql_analysis.py -> reports/sql_results/)
   │
   ▼  Curated BI Views (sql/10_powerbi_data_source.sql)
Power BI Desktop (Fact_Transactions, Dim_Accounts, Dim_SimulationTime, DAX_Measures)
   │
   ▼  Executive Reporting & Presentation (reports/)
```

Reference: [docs/project_architecture.md](docs/project_architecture.md)

---

## 7. Folder Structure

```text
financial-fraud-detection/
├── data/
│   ├── raw/                             # Raw PaySim CSV (git-ignored)
│   ├── processed/                       # Cleaned CSV & quality summaries (git-ignored)
│   └── README.md
├── docs/
│   ├── project_architecture.md
│   ├── dataset_documentation.md
│   ├── methodology.md
│   ├── database_design.md
│   ├── sql_analysis_documentation.md
│   ├── powerbi_data_model.md
│   ├── github_upload_guide.md
│   ├── portfolio_screenshot_checklist.md
│   └── final_github_release_checklist.md
├── excel/
│   └── README.md
├── notebooks/
│   ├── 01_data_understanding.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_data_analysis.ipynb
│   └── 04_fraud_pattern_analysis.ipynb
├── powerbi/
│   ├── README.md
│   ├── dax_measures.md
│   ├── power_query_steps.md
│   ├── dashboard_design.md
│   ├── dashboard_validation.md
│   └── theme.json
├── reports/
│   ├── initial_data_findings.md
│   ├── data_cleaning_report.md
│   ├── fraud_pattern_analysis.md
│   ├── sql_business_insights.md
│   ├── final_business_analysis_report.md
│   ├── executive_summary.md
│   ├── business_recommendations.md
│   ├── final_kpi_report.md
│   ├── project_conclusion.md
│   ├── final_presentation.md
│   ├── final_project_audit.md
│   ├── final_testing_report.md
│   ├── resume_project_description.md
│   ├── project_interview_questions.md
│   ├── final_project_completion_report.md
│   └── sql_results/
├── screenshots/
│   └── powerbi/
├── sql/
│   ├── 01_database_creation.sql
│   ├── 02_table_creation.sql
│   ├── 03_data_quality_checks.sql
│   ├── 04_basic_analysis.sql
│   ├── 05_advanced_analysis.sql
│   ├── 06_business_insights.sql
│   ├── 07_fraud_investigation.sql
│   ├── 08_kpi_analysis.sql
│   ├── 09_performance_analysis.sql
│   └── 10_powerbi_data_source.sql
├── src/
│   ├── __init__.py
│   ├── data_validation.py
│   ├── data_cleaning.py
│   ├── database_connection.py
│   ├── data_loader.py
│   └── sql_analysis.py
├── tests/
│   ├── test_data_validation.py
│   ├── test_data_cleaning.py
│   ├── test_database.py
│   ├── test_sql_analysis.py
│   └── test_powerbi_artifacts.py
├── .env.example
├── .gitignore
├── LICENSE
├── requirements.txt
└── README.md
```

---

## 8. Data Cleaning Methodology

Implemented in [src/data_cleaning.py](src/data_cleaning.py) and [notebooks/02_data_cleaning.ipynb](notebooks/02_data_cleaning.ipynb):
- **Non-Zero-Fill Missing Strategy:** Drops rows only when critical immutable fields (`step`, `type`, `amount`, `nameOrig`, `nameDest`, `isFraud`, `isFlaggedFraud`) are missing; never blindly imputes balance columns to zero.
- **Confirmed Exact Duplicates Only:** Removes only identical full-row duplicates (`keep="first"`) while preserving legitimate transactions with overlapping attributes.
- **Outlier Retention:** Evaluates `amount` via IQR fences and percentiles (`p01`–`p99.9`) without removing outliers, preserving high-value fraud and legitimate transfers.
- **9 Engineered Features:** `transaction_hour_proxy`, `transaction_day`, `origin_balance_change`, `destination_balance_change`, `origin_balance_error`, `destination_balance_error`, `is_high_value_transaction` (distribution-based `p95`), `transaction_category`, and `fraud_status`—leaving all 11 original columns and fraud labels untouched.

---

## 9. Exploratory Data Analysis

Implemented in [notebooks/03_exploratory_data_analysis.ipynb](notebooks/03_exploratory_data_analysis.ipynb):
- Profiles channel distributions (`CASH_IN`, `CASH_OUT`, `DEBIT`, `PAYMENT`, `TRANSFER`), log-transformed amount skewness, hourly/daily simulation cycles, origin-balance depletion, numerical correlations, synthetic account frequency, 10 standardized KPIs, 8 candidate risk signals (with precision & false-positive analysis), and 12 visualizations saved to `reports/charts/eda/`.

---

## 10. SQL Analytics (`sql/01`–`10`)

- **Relational Schema (`sql/01`–`03`):** `accounts` (`ORIGIN`, `DESTINATION`, `BOTH`), `transactions` (`DECIMAL(18,2)` + composite indexes), `transaction_analytics` (1:1), and `etl_load_log`.
- **Analytics & Investigation (`sql/04`–`09`):** 67 SQL statements demonstrating `GROUP BY`, `HAVING`, `CASE WHEN`, joins, multi-CTEs, `ROW_NUMBER()`, `RANK()`, `DENSE_RANK()`, `LAG()`, `LEAD()`, `SUM() OVER()`, `AVG() OVER()`, 10 targeted fraud investigation queries, 15 business KPIs, and `EXPLAIN` index baselines.
- **Python Query Runner:** [src/sql_analysis.py](src/sql_analysis.py) executes parameterized queries and exports 7 CSV tables to `reports/sql_results/`.

---

## 11. Power BI Dashboard

Designed in `powerbi/` with a dark-navy theme ([powerbi/theme.json](powerbi/theme.json)) connected to curated views ([sql/10_powerbi_data_source.sql](sql/10_powerbi_data_source.sql)):
- **Page 1 — Executive Fraud Overview:** 8 KPI cards, 6 channel/trend visuals, 4 slicers.
- **Page 2 — Fraud Investigation:** 5 KPI cards, 6 investigation visuals, conditional-formatted Transaction Investigation Table separating `fraud_status` (`isFraud`) from rule-based `suspicious_indicator_category`.
- **Page 3 — Transaction Intelligence:** 5 KPI cards and 7 channel, simulation-hour, daily, and account-role visuals.

---

## 12. Key Business Insights & Recommendations

- **Key Observed Metrics (PaySim `6,362,620` Records):**
  - **Gross Throughput:** `1,144,392,944,759.77` | **Mean Amount:** `179,861.90` (`Fraud` mean: `1,467,967.30`)
  - **Simulated Fraud (`isFraud = 1`):** `8,213` transactions (**`0.1291%`**) representing **`12,056,415,427.84`** exposure (**`1.0535%`** of value)
  - **100% Channel Concentration:** Simulated fraud occurs solely in `TRANSFER` (`4,097` frauds; `0.7688%` rate) and `CASH_OUT` (`4,116` frauds; `0.1840%` rate)
  - **Legacy Alert Gap (`isFlaggedFraud = 1`):** Caught only `16` transactions (`99.81%` missed)
  - **High-Signal Indicators:** `8,012` frauds (`97.55%`) empty a non-zero origin balance; same-`(step, amount)` `TRANSFER`/`CASH_OUT` pairing hits `98.41%` precision (`4,075 / 4,141`)
- **Consolidated Reports:** [Main Business Analysis Report](reports/final_business_analysis_report.md) | [Executive Summary](reports/executive_summary.md) | [Final KPI Report](reports/final_kpi_report.md) | [Business Recommendations](reports/business_recommendations.md) | [Presentation Outline](reports/final_presentation.md)
- **Core Recommendations (Proposed Improvements):** Multi-signal high-value `TRANSFER`/`CASH_OUT` triage, origin-account depletion alerts (`newbalanceOrig = 0`), distribution-calibrated `p95` (`518,634.20`) thresholds, merchant vs. customer balance rule separation, automated CSV-to-MySQL quality gates, and precision-auditing loops.

---

## 13. Installation & How to Run the Project

### Python Environment Setup
```bash
git clone <your-repository-url>
cd financial-fraud-detection
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

### Dataset Download & Placement
1. Download `PS_20174392719_1491204439457_log.csv` from https://www.kaggle.com/datasets/ealaxi/paysim1.
2. Place it inside `data/raw/PS_20174392719_1491204439457_log.csv`.

### MySQL Database Setup & Data Loading
1. Install **MySQL Server 8.0+** and start the service.
2. Copy `.env.example` to `.env` and fill in `MYSQL_USER` and `MYSQL_PASSWORD` (never commit `.env`):
   ```bash
   cp .env.example .env
   ```
3. Run schema scripts:
   ```bash
   mysql -u <your_user> -p < sql/01_database_creation.sql
   mysql -u <your_user> -p < sql/02_table_creation.sql
   ```
4. Execute Python cleaning & ETL loading:
   ```bash
   python -c "from src.data_cleaning import run_cleaning_pipeline; print(run_cleaning_pipeline())"
   python -c "from src.data_loader import load_cleaned_csv_to_mysql, reconcile_csv_and_mysql; print(load_cleaned_csv_to_mysql()); print(reconcile_csv_and_mysql())"
   mysql -u <your_user> -p < sql/03_data_quality_checks.sql
   ```

### Running Notebooks, SQL Exports & Power BI
- Run `notebooks/01_data_understanding.ipynb`, `02_data_cleaning.ipynb`, and `03_exploratory_data_analysis.ipynb`.
- Export SQL tables: `python -c "from src.sql_analysis import run_all_analytical_exports; print(run_all_analytical_exports())"`.
- Run `sql/10_powerbi_data_source.sql` and follow [powerbi/power_query_steps.md](powerbi/power_query_steps.md) & [powerbi/dashboard_design.md](powerbi/dashboard_design.md) in **Power BI Desktop**.

---

## 14. Screenshots

> **Pending Local Capture:** No screenshots are committed yet because the raw PaySim CSV, MySQL 8.0+, and Power BI Desktop must be run locally. Follow [docs/portfolio_screenshot_checklist.md](docs/portfolio_screenshot_checklist.md) to capture:
- `screenshots/powerbi/page1_executive_fraud_overview.png` *(Pending)*
- `screenshots/powerbi/page2_fraud_investigation.png` *(Pending)*
- `screenshots/powerbi/page3_transaction_intelligence.png` *(Pending)*

---

## 15. Testing

Run the automated test suite from `financial-fraud-detection/`:
```bash
python -m unittest discover -s tests -v
```
See [reports/final_testing_report.md](reports/final_testing_report.md) for current offline test results and conditional live-MySQL integration tests.

---

## 16. Limitations & Future Enhancements

- **Limitations:** Synthetic PaySim data and simulated `isFraud`/`isFlaggedFraud` labels; hourly `step` offsets instead of calendar dates; untracked `M*` merchant destination balances; suspicious signals are triage indicators rather than confirmed fraud; no production banking deployment or measured savings.
- **Future Enhancements:** One-command CLI pipeline runner, automated `openpyxl` Excel reconciliation workbook generation, and multi-signal threshold optimization curves.

---

## 17. Author & License

- **Author:** Dinesh Reddy Chada *(add your LinkedIn and GitHub profile links before pushing)*
- **License:** [MIT License](LICENSE)
