# Final Testing Report — Financial Fraud Detection & Transaction Intelligence

**Test Runner:** `.\.venv\Scripts\python.exe -m pytest -v tests`  
**Python Environment:** Python 3.12.10 (`pandas 3.1.2`, `numpy 2.5.5`, `mysql-connector-python 26.10.0`, `SQLAlchemy 2.1.10`, `pytest 9.2.0`)  
**MySQL Environment:** MySQL Server 8.4.9 (`financial_fraud_db` populated with `6,362,620` rows & `9,073,900` accounts)

---

## 1. Executed Test Results Summary

| Test Suite File | Scope Covered | Total | Passed | Skipped | Failed |
| :--- | :--- | :-: | :-: | :-: | :-: |
| [test_data_validation.py](../tests/test_data_validation.py) | Missing file errors, required columns, nulls, duplicates, negative amounts, invalid types, non-binary fraud labels, merchant `M*` balance checks, business rules, final dataset validation | 8 | 8 | 0 | 0 |
| [test_data_cleaning.py](../tests/test_data_cleaning.py) | Non-zero-fill missing value handling, exact duplicate removal, type standardization & invalid-label guards, outlier retention, 9 engineered features, raw-dir write guard, end-to-end `run_cleaning_pipeline` on temp CSV | 7 | 7 | 0 | 0 |
| [test_database.py](../tests/test_database.py) | 7 offline unit tests (SQL DDL checks, `.env` credential guard, driver/server error handling, 20-col schema check, `ORIGIN`/`DESTINATION`/`BOTH` role resolution, mocked batch commit & rollback) + **2 live MySQL integration tests** (`test_tables_exist_and_integrity_checks_pass`, `test_csv_mysql_reconciliation` on `6,362,620` rows) | 9 | 9 | 0 | 0 |
| [test_sql_analysis.py](../tests/test_sql_analysis.py) | Phase 6 SQL file presence & valid table references, 7 export query keys, parameterized query binding (`%s`), SQL exception propagation, Task 1 DB gate | 5 | 5 | 0 | 0 |
| [test_powerbi_artifacts.py](../tests/test_powerbi_artifacts.py) | Phase 7 file existence, `powerbi/theme.json` palette validation, `sql/10_powerbi_data_source.sql` view definitions | 3 | 3 | 0 | 0 |
| **Total** | **All Offline Unit & Live MySQL Integration Tests** | **32** | **32** | **0** | **0** |

---

## 2. Live Database & Pipeline Verification Scope
- **Full-Scale PaySim Execution (`6,362,620` rows):** Verified across `01_data_understanding.ipynb`, `02_data_cleaning.ipynb`, `03_exploratory_data_analysis.ipynb`, `financial_fraud_db` MySQL load, `sql/03`/`06`/`09`/`10`, and `src/sql_analysis.py::run_all_analytical_exports()` (7 exported CSVs in `reports/sql_results/`).
- **Remaining Manual UI Verification:** Power BI Desktop (`2.161.732.0`) interactive `.pbix` build and `screenshots/powerbi/*.png` export (cannot be automated headlessly without GUI interaction).
