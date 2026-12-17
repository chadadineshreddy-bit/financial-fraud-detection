# Project Architecture — Financial Fraud Detection & Transaction Intelligence

## 1. Architectural Overview

**Financial Fraud Detection & Transaction Intelligence** is an end-to-end data analytics and data engineering system designed to ingest, validate, store, and investigate high-volume financial transaction records. Rather than treating fraud detection purely as a black-box machine learning exercise, this architecture emphasizes **deterministic data engineering, relational SQL analytics, statistical profiling in Python, spreadsheet auditing in Excel, and executive visualization in Power BI**.

```mermaid
flowchart LR
    A["1. Data Collection\n(PaySim CSV in data/raw/)"] --> B["2. Data Understanding\n(01_data_understanding.ipynb)"]
    B --> C["3. Data Cleaning\n(src/data_cleaning.py)"]
    C --> D["4. Data Validation\n(src/data_validation.py & tests/)"]
    D --> E["5. Exploratory Data Analysis\n(03 & 04 Notebooks)"]
    D --> F["6. MySQL 8.0+ Storage\n(src/data_loader.py & sql/01-03)"]
    F --> G["7. SQL Fraud Investigation\n(sql/04-06)"]
    G --> H["8. Power BI & Excel\n(powerbi/ & excel/)"]
    E --> I["9. Business Insights\n(reports/business_insights.md)"]
    G --> I
    H --> J["10. Final Reporting\n(reports/ & screenshots/)"]
    I --> J
```

---

## 2. End-to-End 10-Stage Pipeline

### Stage 1: Data Collection
- **Input Location:** `data/raw/`
- **Source Strategy:** Uses the publicly available **PaySim** dataset (*Synthetic Financial Datasets for Fraud Detection* on Kaggle).
- **Governance:** Raw files are treated as immutable source artifacts and excluded from Git version control via `.gitignore`.
- **Integrity Rule:** Real-world fraud labels are never fabricated; simulated labels (`isFraud`, `isFlaggedFraud`) are explicitly tracked as synthetic scenarios.

### Stage 2: Data Understanding
- **Primary Artifact:** `notebooks/01_data_understanding.ipynb`
- **Activities:**
  - Inspect dataset dimensions, column names, storage types, and memory footprint.
  - Profile categorical distributions (`type`), numerical ranges (`amount`, balances), and time-step span (`step`).
  - Document baseline class imbalance between legitimate transactions and simulated fraud events.
  - Catalog edge cases (e.g., merchant destination accounts without balance tracking, zero-amount records, or balance arithmetic mismatches).

### Stage 3: Data Cleaning
- **Primary Artifacts:** `src/data_cleaning.py`, `notebooks/02_data_cleaning.ipynb`, `data/processed/`
- **Activities:**
  - Implement modular, testable Python functions for whitespace trimming, type casting, and consistent schema formatting.
  - Derive analytical helper fields where appropriate (e.g., balance delta checks for originator and destination accounts, simulated day/hour extracted from `step`) without altering or fabricating ground-truth labels.
  - Persist cleaned outputs to `data/processed/` for reproducible downstream loading.

### Stage 4: Data Validation
- **Primary Artifacts:** `src/data_validation.py`, `tests/test_data_validation.py`, `tests/test_data_cleaning.py`, `reports/data_quality_report.md`
- **Activities:**
  - Enforce schema contracts: required columns, permitted `type` enum values, non-negative monetary amounts, and binary flag constraints (`0` or `1`).
  - Verify record uniqueness or duplicate-handling rules and log anomaly counts transparently.
  - Run automated `pytest` unit tests to guarantee cleaning and validation logic behave deterministically.

### Stage 5: Exploratory Data Analysis (EDA)
- **Primary Artifacts:** `notebooks/03_exploratory_data_analysis.ipynb`, `notebooks/04_fraud_pattern_analysis.ipynb`
- **Activities:**
  - Analyze transaction frequency and monetary volume across transaction channels (`PAYMENT`, `TRANSFER`, `CASH_OUT`, `DEBIT`, `CASH_IN`).
  - Examine temporal trends across hourly `step` intervals.
  - Investigate simulated fraud concentration by channel, transaction size, and pre-/post-transaction balance shifts.
  - Visualize distributions with `matplotlib` and `seaborn`, documenting only observed, reproducible figures.

### Stage 6: MySQL Database Storage
- **Primary Artifacts:** `src/database_connection.py`, `src/data_loader.py`, `sql/01_database_creation.sql`, `sql/02_table_creation.sql`, `sql/03_data_quality_checks.sql`
- **Activities:**
  - Manage MySQL 8.0+ connectivity exclusively through environment variables (`.env` loaded via `python-dotenv`, never hardcoded credentials).
  - Provision the analytical database schema using `DECIMAL` precision for currency fields and appropriate indexes on `step`, `type`, `nameOrig`, `nameDest`, `isFraud`, and `isFlaggedFraud`.
  - Load validated records in memory-safe chunks using `src/data_loader.py`.
  - Run `sql/03_data_quality_checks.sql` post-load to verify row parity and constraint integrity against Python source counts.

### Stage 7: SQL-Based Fraud Investigation
- **Primary Artifacts:** `sql/04_basic_analysis.sql`, `sql/05_advanced_analysis.sql`, `sql/06_business_insights.sql`
- **Activities:**
  - **Basic Analysis:** Volume, total value, average ticket size, and simulated fraud incidence per transaction type.
  - **Advanced Analysis:** CTEs, window functions, running exposure totals, account-level velocity/repeat profiling, and originator balance depletion patterns.
  - **Business Investigation:** Quantify the gap between rule-based system flags (`isFlaggedFraud`) and simulated actual fraud (`isFraud`), identifying unflagged exposure.

### Stage 8: Power BI Dashboard Development & Excel Auditing
- **Primary Artifacts:** `powerbi/`, `excel/`, `screenshots/`
- **Activities:**
  - Connect **Power BI** to curated MySQL views/tables (or validated analytical exports) to build interactive multi-page dashboards covering Executive KPIs, Channel Risk, Fraud Pattern Intelligence, and Rule Effectiveness.
  - Use **Excel** workbooks for ad-hoc pivot reconciliation, threshold sensitivity checks, and stakeholder-ready summary tables.
  - Store dashboard screenshots in `screenshots/` once built from real analytical outputs (no dummy figures).

### Stage 9: Business Insights
- **Primary Artifact:** `reports/business_insights.md`
- **Activities:**
  - Translate SQL and Python findings into clear business risk metrics: financial exposure at risk, high-risk transaction pathways, false-negative rates of existing static thresholds, and operational monitoring recommendations.
  - Clearly frame all findings within the scope and limitations of the simulated PaySim dataset.

### Stage 10: Final Reporting
- **Primary Artifacts:** `README.md`, `reports/data_quality_report.md`, `reports/business_insights.md`, `screenshots/`
- **Activities:**
  - Consolidate architecture documentation, reproducible setup instructions, verified query outputs, data quality sign-offs, and visual dashboard captures into a cohesive portfolio repository.

---

## 3. Cross-Cutting Engineering & Security Standards

- **Credential Management:** Database host, port, user, password, and schema are configured via `.env` (templated by `.env.example`) and excluded from Git via `.gitignore`.
- **Reproducibility:** Pin dependencies in `requirements.txt`, isolate transformations in `src/`, and validate logic with `pytest`.
- **Analytical Integrity:** Every metric reported in SQL, Python, Excel, Power BI, and Markdown reports must trace directly to observed dataset outputs.
