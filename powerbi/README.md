# Power BI Dashboards & BI Layer

This directory contains the complete design specification, dark-navy UI theme, Power Query preparation guide, DAX measures reference, and MySQL-to-Power BI validation checklist for **Financial Fraud Detection & Transaction Intelligence**.

> **Environment Status:** Power BI Desktop (`PBIDesktop.exe`) is not installed in the current environment, and `financial_fraud_db` has not yet been provisioned on a local MySQL instance. Per project integrity rules, **no fake `.pbix` file or fabricated dashboard screenshots were created**. Follow the manual build guide below once MySQL and Power BI Desktop are available locally.

---

## Power BI Project Files

| File | Purpose |
| :--- | :--- |
| [sql/10_powerbi_data_source.sql](../sql/10_powerbi_data_source.sql) | Curated MySQL views (`vw_pbi_transactions_fact`, `vw_pbi_accounts_dim`, `vw_pbi_simulation_time_dim`, `vw_pbi_kpi_reconciliation`) |
| [docs/powerbi_data_model.md](../docs/powerbi_data_model.md) | Star-schema data model, keys, and `1:*` single-direction relationships |
| [dax_measures.md](dax_measures.md) | All 15 standardized DAX KPIs + investigation & formatting measures |
| [power_query_steps.md](power_query_steps.md) | Step-by-step MySQL connector, type validation, and refresh guide |
| [dashboard_design.md](dashboard_design.md) | Detailed 3-page layout, visuals, conditional formatting, tooltips, and drill-through specs |
| [dashboard_validation.md](dashboard_validation.md) | Reconciliation checklist comparing Power BI against MySQL KPIs |
| [theme.json](theme.json) | Dark navy/charcoal Power BI theme (`#101827` canvas, `#1B2638` cards, `#EF4444` fraud, `#14B8A6` non-fraud) |
| `../screenshots/powerbi/` | Target directory for verified Power BI dashboard screenshots |

---

## Quick Build Sequence in Power BI Desktop
1. Provision MySQL 8.0+ (`sql/01`–`02`), load `cleaned_transactions.csv` (`src/data_loader.py`), and run [sql/10_powerbi_data_source.sql](../sql/10_powerbi_data_source.sql).
2. Open Power BI Desktop and import [theme.json](theme.json) (**View → Themes → Browse for themes**).
3. Connect to `financial_fraud_db` following [power_query_steps.md](power_query_steps.md) and load the 3 curated views.
4. Configure relationships per [docs/powerbi_data_model.md](../docs/powerbi_data_model.md) and create `DAX_Measures` from [dax_measures.md](dax_measures.md).
5. Build Pages 1–3 following [dashboard_design.md](dashboard_design.md), validate KPIs against `vw_pbi_kpi_reconciliation` ([dashboard_validation.md](dashboard_validation.md)), save your `.pbix` here, and export screenshots to `screenshots/powerbi/`.
