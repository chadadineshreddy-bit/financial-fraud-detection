# Final GitHub Release Checklist

Review this checklist before publishing `financial-fraud-detection/` as a public GitHub portfolio repository. Items unchecked below require local dataset/MySQL/Power BI execution on your workstation.

- [ ] Project runs end-to-end locally using documented setup steps *(Phases 1–4 Python notebooks, `cleaned_transactions.csv`, and 23 PNG charts verified on `6,362,620` PaySim rows; MySQL & Power BI desktop steps pending local install)*
- [x] `README.md` is complete, structured, and includes PaySim synthetic data disclosure
- [x] Dependencies are listed in `requirements.txt` (and verified in `.venv`)
- [x] Dataset source (`https://www.kaggle.com/datasets/ealaxi/paysim1`) and placement rules are documented
- [x] Raw data directory (`data/raw/`) is preserved and `.gitignore` prevents accidental CSV commits
- [x] No credentials, `.env`, API keys, or secrets are committed (`.env.example` uses placeholders only)
- [x] SQL scripts (`sql/01`–`10`) are cleanly organized and numbered
- [x] Python modules (`src/`) are modular, documented, and free of hardcoded passwords
- [x] Power BI theme, star-schema model, Power Query guide, DAX measures, and 3-page layout instructions are available (`powerbi/`)
- [x] Business reports, KPI definitions, recommendations, and presentation outline are included (`reports/`)
- [x] Automated offline `pytest` unit tests have been executed and documented in `reports/final_testing_report.md` (`30 passed, 2 skipped, 0 warnings`)
- [ ] Genuine Power BI & MySQL Workbench screenshots captured and linked after local desktop setup (`docs/portfolio_screenshot_checklist.md`; 23 Python EDA/cleaning PNGs already generated)
- [x] Resume points (`reports/resume_project_description.md`) strictly match implemented and verified work
- [ ] Final pre-push review after populating empirical KPIs, SQL exports, and Power BI screenshots
