# Portfolio Screenshot Checklist

Capture these **9 genuine screenshots** after staging the PaySim CSV, loading MySQL 8.0+, running SQL exports, and building the Power BI `.pbix` locally. Never use fabricated or edited screenshots.

| # | Screenshot Item | Where to Capture | Suggested Filename | Status |
| :-: | :--- | :--- | :--- | :---: |
| 1 | **Project Folder Structure** | VS Code Explorer or `tree` terminal output showing `src/`, `sql/`, `powerbi/`, `reports/`, `docs/`, `tests/` | `screenshots/01_project_structure.png` | Pending |
| 2 | **Python Data Cleaning Output** | Executed `notebooks/02_data_cleaning.ipynb` showing before/after row summary & validation pass | `screenshots/02_python_cleaning_output.png` | Pending |
| 3 | **EDA Visualizations** | Key charts generated in `reports/charts/eda/` (Fraud by Type, Amount Violin Plot, Correlation Heatmap) | `reports/charts/eda/*.png` | Pending |
| 4 | **MySQL Database Tables** | MySQL Workbench `SHOW TABLES` + `DESCRIBE transactions` + row count check (`sql/03_data_quality_checks.sql`) | `screenshots/04_mysql_tables_and_counts.png` | Pending |
| 5 | **SQL Query Results** | MySQL Workbench output of KPI summary (`sql/08_kpi_analysis.sql`) or CTE/window query (`sql/05_advanced_analysis.sql`) | `screenshots/05_sql_query_results.png` | Pending |
| 6 | **Power BI: Executive Fraud Overview** | Full 16:9 capture of Power BI Page 1 (`powerbi/dashboard_design.md`) | `screenshots/powerbi/page1_executive_fraud_overview.png` | Pending |
| 7 | **Power BI: Fraud Investigation** | Full 16:9 capture of Power BI Page 2 showing KPIs, indicator breakdown & conditional table | `screenshots/powerbi/page2_fraud_investigation.png` | Pending |
| 8 | **Power BI: Transaction Intelligence** | Full 16:9 capture of Power BI Page 3 showing channel/time/account behavior | `screenshots/powerbi/page3_transaction_intelligence.png` | Pending |
| 9 | **Final Business Report** | Rendered view of `reports/final_business_analysis_report.md` or `reports/executive_summary.md` | `screenshots/09_final_business_report.png` | Pending |

## Capture Tips
- Use `1920x1080` or crisp `16:9` full-screen view with consistent zoom (`100%`).
- Ensure no local usernames, passwords, or `.env` files appear in terminal/IDE screenshots.
- After saving screenshots, link them cleanly in the root `README.md`.
