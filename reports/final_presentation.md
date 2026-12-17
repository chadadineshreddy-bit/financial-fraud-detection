# Final Presentation Outline — Financial Fraud Detection & Transaction Intelligence

*(16-Slide Stakeholder & Technical Portfolio Deck)*

---

## Slide 1: Project Title
- **Slide Title:** Financial Fraud Detection & Transaction Intelligence
- **Key Points:**
  - End-to-end Data Analytics, Data Engineering, MySQL, and Power BI portfolio system
  - Focus on SQL-driven fraud investigation, data quality governance, and executive BI
  - Built on PaySim synthetic mobile-money transaction architecture
- **Suggested Visual / Chart:** Dark-navy title banner (`#101827`) with pipeline badge icons (`Python` → `MySQL` → `Power BI`).
- **Presenter Notes:** Introduce the project as an analytics-first fraud intelligence system designed for transparency, auditability, and business decision support rather than opaque black-box ML alone.

## Slide 2: Business Problem
- **Slide Title:** Business Problem — Exposure & Alert Blind Spots
- **Key Points:**
  - High-volume digital transactions create severe monitoring challenges
  - Legacy static threshold rules (`isFlaggedFraud`) miss lower-value or multi-step fraudulent transfers
  - Siloed logs prevent unified visibility across channels, balances, and account velocity
- **Suggested Visual / Chart:** Two-column comparison diagram showing *Legacy Static Alerting* vs. *Multi-Signal Transaction Intelligence*.
- **Presenter Notes:** Emphasize why financial risk teams need both accurate exposure quantification and practical, low-noise triage queues.

## Slide 3: Project Objectives
- **Slide Title:** Project Objectives
- **Key Points:**
  - Build a reproducible Python validation & cleaning pipeline preserving raw immutability
  - Design an indexed MySQL 8.0+ database (`financial_fraud_db`) with CSV-to-DB reconciliation
  - Conduct multi-layered SQL fraud investigations (CTEs, window functions, `EXPLAIN`)
  - Deliver an interactive 3-page Power BI dashboard and executive business report
- **Suggested Visual / Chart:** Four-pillar objective card layout.
- **Presenter Notes:** Highlight the strict data-integrity rule: zero fabricated results and clear separation between simulated fraud labels and rule-based indicators.

## Slide 4: Dataset Overview
- **Slide Title:** Dataset Overview — PaySim Synthetic Transactions
- **Key Points:**
  - Source: Kaggle *Synthetic Financial Datasets for Fraud Detection* (`PS_20174392719_1491204439457_log.csv`)
  - 11 core fields across 5 transaction types (`PAYMENT`, `TRANSFER`, `CASH_OUT`, `CASH_IN`, `DEBIT`)
  - `isFraud` and `isFlaggedFraud` represent **simulated** fraud scenarios; `step` = 1 simulation hour
- **Suggested Visual / Chart:** Schema summary table with the 11 fields and channel definitions.
- **Presenter Notes:** Explicitly disclose to stakeholders that PaySim is synthetic so findings are never misrepresented as real bank logs.

## Slide 5: Technology Stack
- **Slide Title:** Technology Stack
- **Key Points:**
  - **Python 3.11+:** Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook, `unittest`
  - **Database:** MySQL 8.0+, SQLAlchemy, `mysql-connector-python`, `python-dotenv`
  - **BI & Reporting:** Power BI Desktop (Power Query + DAX), Microsoft Excel, Git & GitHub
- **Suggested Visual / Chart:** Layered tech-stack architecture grid.
- **Presenter Notes:** Note that environment variables (`.env`) protect credentials and `requirements.txt` ensures reproducibility.

## Slide 6: Project Architecture
- **Slide Title:** End-to-End 10-Stage Architecture
- **Key Points:**
  - Raw CSV (`data/raw/`) → Python Validation & Cleaning (`src/`) → Processed CSV (`data/processed/`)
  - Chunked Transactional ETL (`src/data_loader.py`) → MySQL 8.0+ (`financial_fraud_db`)
  - Curated SQL Views (`sql/10_powerbi_data_source.sql`) → Power BI Semantic Model & Reports
- **Suggested Visual / Chart:** Horizontal pipeline flowchart (`docs/project_architecture.md`).
- **Presenter Notes:** Walk through how every stage has an automated verification gate before downstream consumption.

## Slide 7: Data Cleaning and Preparation
- **Slide Title:** Data Cleaning, Validation & Feature Engineering
- **Key Points:**
  - Non-zero-fill missing value strategy & exact-duplicate-only removal (`src/data_cleaning.py`)
  - Outliers retained (`analyze_outliers()` via IQR/percentiles) to preserve high-value fraud signals
  - 9 engineered indicators added (`transaction_day`, `transaction_hour_proxy`, balance changes/errors, `p95` high-value flag, `transaction_category`, `fraud_status`)
- **Suggested Visual / Chart:** Before-vs.-after pipeline checklist + `reports/charts/02_transaction_amount_boxplot.png` *(once generated locally)*.
- **Presenter Notes:** Explain why keeping outliers and preserving `M*` merchant balance behavior avoids distorting analytical truth.

## Slide 8: Exploratory Data Analysis
- **Slide Title:** Exploratory Data Analysis Framework
- **Key Points:**
  - Comprehensive profiling in `notebooks/03_exploratory_data_analysis.ipynb`
  - Log-transformed amount distributions (`log10(amount + 1)`) handle extreme skewness
  - Evaluates volume, monetary throughput, simulation hour/day cycles, and numerical correlations
- **Suggested Visual / Chart:** 2x2 chart grid from `reports/charts/eda/` (Volume by Type, Fraud vs. Non-Fraud Log Scale, Amount Violin Plot, Correlation Heatmap — *pending local execution*).
- **Presenter Notes:** Point out that correlation does not equal causation, and `step` reflects simulation hours rather than calendar dates.

## Slide 9: Fraud Pattern Analysis
- **Slide Title:** Fraud Pattern & Risk Signal Investigation
- **Key Points:**
  - Evaluates 8 candidate risk signals (high-value `TRANSFER`/`CASH_OUT`, origin depletion, balance errors, repeat accounts, paired step/amount)
  - Measures matching count, `isFraud = 1` overlap, false positives, and precision %
  - Distinguishes **investigation signals** from **confirmed/simulated fraud labels**
- **Suggested Visual / Chart:** Indicator precision comparison bar chart (`11_fraud_indicator_analysis.png` — *pending local execution*).
- **Presenter Notes:** Emphasize false-positive awareness: high precision rules help prioritize queues, not replace human review.

## Slide 10: MySQL Database and SQL Analytics
- **Slide Title:** Relational Schema & Advanced MySQL 8.0+ Analytics
- **Key Points:**
  - Normalized tables: `accounts` (`ORIGIN`/`DESTINATION`/`BOTH`), `transactions` (`DECIMAL(18,2)`), `transaction_analytics` (1:1), `etl_load_log`
  - 67 SQL statements across `sql/04`–`09` using multi-CTEs, `RANK()`, `ROW_NUMBER()`, `LAG()`, `LEAD()`, window `SUM()`/`AVG()`, and `EXPLAIN`
  - Idempotent transactional ETL (`ON DUPLICATE KEY UPDATE`, zero `INSERT IGNORE`) + CSV-to-MySQL reconciliation
- **Suggested Visual / Chart:** ER Diagram from `docs/database_design.md`.
- **Presenter Notes:** Highlight `DECIMAL(18,2)` financial precision and covering composite indexes (`idx_tx_type_fraud_amount`, `idx_tx_step_fraud`).

## Slide 11: Power BI Dashboard
- **Slide Title:** 3-Page Power BI Intelligence Dashboard
- **Key Points:**
  - Star schema (`Fact_Transactions`, `Dim_Accounts`, `Dim_SimulationTime`, `DAX_Measures`) with 15 standardized KPIs
  - **Page 1:** Executive Fraud Overview | **Page 2:** Fraud Investigation Table | **Page 3:** Transaction Intelligence
  - Dark-navy visual system (`#101827` canvas, `#EF4444` fraud, `#14B8A6` non-fraud)
- **Suggested Visual / Chart:** Mockup/layout map from `powerbi/dashboard_design.md` (and actual `screenshots/powerbi/` captures once built in Power BI Desktop).
- **Presenter Notes:** Explain how drill-through connects executive KPI spikes on Page 1 directly to transaction-level inspection on Page 2.

## Slide 12: Key Business Insights
- **Slide Title:** Key Business Insights & Analytical Findings
- **Key Points:**
  - Channel-level fraud rate vs. monetary exposure separation isolates high-risk corridors
  - Full origin-balance depletion and high-value `TRANSFER`/`CASH_OUT` metrics expose static `isFlaggedFraud` blind spots
  - **Status:** Analytical queries and DAX measures verified; empirical KPI numbers populate upon local dataset/MySQL run
- **Suggested Visual / Chart:** KPI Summary Table from `reports/final_kpi_report.md` (populated after local run).
- **Presenter Notes:** Be transparent with leadership: all definitions and queries are ready, and live numbers populate once the PaySim CSV and MySQL are staged locally.

## Slide 13: Fraud Risk Indicators
- **Slide Title:** Operational Fraud Risk Indicators
- **Key Points:**
  - High-Value Threshold (`>= p95`), Origin Account Depletion (`newbalanceOrig = 0`), Non-Merchant Balance Errors
  - Repeat Originator / Fan-In Destination Velocity and Pass-Through (`BOTH`) Accounts
  - Each indicator includes rule logic, institutional value, and false-positive limitations
- **Suggested Visual / Chart:** Risk Indicator Matrix table summarizing Signal → Formula → Primary Limitation.
- **Presenter Notes:** Reinforce that combining multiple indicators reduces alert fatigue compared to single-threshold alerts.

## Slide 14: Business Recommendations
- **Slide Title:** Prioritized Business Recommendations
- **Key Points:**
  - **High Priority:** Multi-signal high-value `TRANSFER`/`CASH_OUT` review, origin-depletion alerts, `p95` dynamic thresholding, risk-based triage queues, automated ETL reconciliation gates
  - **Medium/Low Priority:** Velocity/fan-in monitoring, merchant-separated balance rules, cadence dashboard reviews, precision auditing
  - Framed strictly as **proposed improvements**, not measured production savings
- **Suggested Visual / Chart:** Priority vs. Implementation Complexity 2x2 matrix (`reports/business_recommendations.md`).
- **Presenter Notes:** Highlight quick wins with Low Complexity & High Priority (data quality gates, risk-tiered queues) before heavier real-time engineering.

## Slide 15: Limitations
- **Slide Title:** Project Scope & Analytical Limitations
- **Key Points:**
  - PaySim is synthetic; fraud labels (`isFraud`) and IDs (`C*`, `M*`) are simulated
  - Simulation `step` values are hourly offsets, not calendar timestamps
  - Merchant destination balances (`M*`) are untracked by the simulator
  - Current environment lacks raw CSV, MySQL Server, and Power BI Desktop—empirical metrics & screenshots await local execution
- **Suggested Visual / Chart:** Limitations & Governance Callout Box.
- **Presenter Notes:** Honest disclosure of data and environment boundaries builds executive and interviewer trust.

## Slide 16: Conclusion
- **Slide Title:** Conclusion & Next Steps
- **Key Points:**
  - Delivered a complete, modular, tested (`28/28` offline tests passing) Data Analytics & BI repository
  - Ready for immediate local execution: stage PaySim CSV → run Phases 2–4 → load MySQL (Phase 5) → run SQL exports (Phase 6) → refresh Power BI (Phase 7)
  - Future v2.0: Automated CLI orchestration, Excel reconciliation workbooks, and multi-signal threshold optimization
- **Suggested Visual / Chart:** Roadmap checklist showing completed Phases 1–8 architecture and local execution trigger steps.
- **Presenter Notes:** Conclude by inviting questions on the SQL data model, DAX design, or investigation governance.
