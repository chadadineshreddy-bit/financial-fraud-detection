# ATS-Friendly Resume Project Content

Target Roles: **Data Analyst | Junior Data Analyst | Business Intelligence Analyst | Reporting Analyst**

> **Honesty & Accuracy Note:** Every bullet point below reflects implemented and verified repository deliverables only. No percentages, accuracy scores, performance speedups, or financial savings are invented. Once you run the pipeline locally on the PaySim CSV, you may add your actual observed row/KPI counts if desired.

---

## A. Project Title
**Financial Fraud Detection & Transaction Intelligence**

---

## B. Short Project Description (Two Lines)
Designed and built an end-to-end financial transaction analytics and fraud intelligence workflow using Python, MySQL 8.0+, advanced SQL, and Power BI on the synthetic PaySim mobile-money dataset. Implemented modular data validation, relational ETL loading, multi-signal risk queries, and a 3-page interactive BI dashboard blueprint to evaluate transaction patterns and rule-based alert coverage.

---

## C. Resume Bullet Points (ATS-Friendly)

- **Python Data Cleaning & Validation:** Built modular preprocessing and validation pipelines in Python (`Pandas`, `NumPy`, `unittest`) to audit schema contracts, missing values, exact duplicates, IQR outliers, and balance discrepancies while engineering 9 analytical features without altering raw transaction labels.
- **Exploratory Data Analysis:** Developed structured Jupyter notebooks (`Matplotlib`, `Seaborn`) to analyze transaction channel distributions, log-transformed amount skewness, simulation time trends, and 8 multi-signal fraud investigation indicators.
- **MySQL Database & ETL Engineering:** Architected a normalized MySQL 8.0+ database (`accounts`, `transactions`, `transaction_analytics`, `etl_load_log`) using `DECIMAL(18,2)` precision, composite indexes, environment-based credentials, and idempotent chunked batch loading with CSV-to-database reconciliation.
- **Advanced SQL Analytics:** Authored analytical SQL scripts (`sql/04`–`10`) leveraging multi-table joins, CTEs, window functions (`ROW_NUMBER`, `RANK`, `DENSE_RANK`, `LAG`, `LEAD`, `SUM/AVG OVER`), conditional aggregation, `EXPLAIN` index comparisons, and 15 standardized business KPIs.
- **Power BI & Executive Reporting:** Designed a star-schema Power BI semantic model (`Fact_Transactions`, `Dim_Accounts`, `Dim_SimulationTime`), 15+ DAX measures, and a 3-page dark-navy dashboard specification alongside executive reports translating risk indicators into prioritized monitoring recommendations.

---

## D. Technical Skills Demonstrated

- **Programming and Data Analysis:** Python 3.11+, Pandas, NumPy, Jupyter Notebook, `unittest`, `pytest`
- **Database and SQL:** MySQL 8.0+, SQL (DDL, Views, Joins, Subqueries, CTEs, Window Functions, `EXPLAIN`), SQLAlchemy, `mysql-connector-python`, `python-dotenv`
- **Business Intelligence:** Power BI Desktop, Power Query (M), DAX (Measures, `CALCULATE`, `DIVIDE`, `USERELATIONSHIP`), Star-Schema Data Modeling, Microsoft Excel (`openpyxl`)
- **Data Visualization:** Matplotlib, Seaborn, Power BI Custom JSON Themes, KPI Cards, Conditional Formatting
- **Tools and Platforms:** Git, GitHub, MySQL Workbench, VS Code

---

## E. 60–90 Second Interview Explanation (Fresher-Friendly)

> "For my portfolio project, **Financial Fraud Detection & Transaction Intelligence**, I built an end-to-end analytics pipeline focused on SQL, Python, MySQL, and Power BI rather than treating fraud purely as a black-box machine learning problem.
>
> I used the public PaySim synthetic mobile-money dataset schema and started by building reusable Python validation and cleaning modules. Instead of blindly replacing missing values with zeros or deleting high-value outliers—which can actually be high-risk fraud—I kept outliers intact, documented merchant balance simulation behavior, and engineered 9 analytical features like balance errors, simulation day/hour proxies, and a 95th-percentile high-value flag.
>
> Next, I designed a relational MySQL 8.0+ database separating raw transactions, engineered analytics, and synthetic account roles (`ORIGIN`, `DESTINATION`, `BOTH`), along with an idempotent batch loader and CSV-to-database reconciliation checks.
>
> On top of MySQL, I wrote 67 analytical SQL statements using CTEs, window functions like `RANK` and `LAG`, and `EXPLAIN` plans to evaluate 15 standardized KPIs and 10 fraud investigation patterns—always separating rule-based suspicious indicators from simulated fraud labels.
>
> Finally, I designed a 3-page star-schema Power BI dashboard with 15+ DAX measures and wrote executive business recommendations focused on multi-signal triage queues and automated data quality gates."
