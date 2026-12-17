# Power Query (M) Transformation & Connection Guide

Because Python (Phase 3) and MySQL views ([sql/10_powerbi_data_source.sql](../sql/10_powerbi_data_source.sql)) already complete data cleaning, type standardization, and analytical feature engineering, Power Query should remain **lightweight and query-folding friendly** without duplicating Python transformations.

---

## 1. MySQL Database Connection Setup

1. **Prerequisites:**
   - Ensure MySQL Server 8.0+ is running with `financial_fraud_db` populated and `sql/10_powerbi_data_source.sql` executed.
   - Install the official **MySQL Connector/NET** (for Power BI's native MySQL Database connector) or **MySQL ODBC 8.0 Unicode Driver**.
2. **Connect from Power BI Desktop:**
   - Open **Home → Get Data → MySQL database** (or **ODBC**).
   - **Server:** `localhost` (or Power Query Parameter `pMySQLServer`, e.g., `localhost:3306`).
   - **Database:** `financial_fraud_db` (or Parameter `pMySQLDatabase`).
   - **Authentication:** Select **Database** credentials and enter your local MySQL user/password directly in Power BI Desktop's encrypted credential store (**never store passwords in `.m` scripts or repository files**).
3. **Select Curated Views:**
   - `vw_pbi_transactions_fact` → rename query to `Fact_Transactions`
   - `vw_pbi_accounts_dim` → rename query to `Dim_Accounts`
   - `vw_pbi_simulation_time_dim` → rename query to `Dim_SimulationTime`

---

## 2. Power Query Preparation Steps

### 2.1 Data Type Validation
Verify Power Query assigns exact types matching MySQL without loss of decimal precision:
- `transaction_id`, `step`, `transaction_day`, `transaction_hour_proxy`, `isFraud`, `isFlaggedFraud`, `is_high_value_transaction`, `empties_origin_balance_flag`, `non_merchant_balance_inconsistency_flag`, `suspicious_indicator_flag` → **Whole Number (`Int64.Type`)**
- `amount`, `oldbalanceOrg`, `newbalanceOrig`, `oldbalanceDest`, `newbalanceDest`, `origin_balance_change`, `destination_balance_change`, `origin_balance_error`, `destination_balance_error` → **Fixed Decimal Number / Decimal (`Currency.Type` or `type number`)**
- `type`, `transaction_category`, `nameOrig`, `nameDest`, `fraud_status`, `flagged_status`, `suspicious_indicator_category` → **Text (`type text`)**

### 2.2 Column Renaming & Modeling Polish
- Keep exact backend names in Power Query (or expose clean display aliases in Report View visuals) so SQL-to-Power BI debugging remains traceable.
- In Model View, hide technical foreign keys (`step` on `Fact_Transactions` when slicing via `Dim_SimulationTime`) and set **Summarize By → Do Not Summarize** on `transaction_id`, `step`, `transaction_day`, `transaction_hour_proxy`, `isFraud`, and `isFlaggedFraud`.

### 2.3 Null Handling Policy
- Zero nulls are expected in validated MySQL tables (`sql/03_data_quality_checks.sql`).
- Do **not** insert blanket `Replace Value (null -> 0)` steps in Power Query; if unexpected nulls ever appear, investigate upstream ETL rather than masking them in BI.

### 2.4 Reference M Pattern (Parameterized Source)
```powerquery
let
    Source = MySQL.Database(pMySQLServer, pMySQLDatabase, [ReturnSingleDatabase=true]),
    FactView = Source{[Schema="financial_fraud_db", Item="vw_pbi_transactions_fact"]}[Data],
    TypedTable = Table.TransformColumnTypes(
        FactView,
        {
            {"transaction_id", Int64.Type},
            {"step", Int64.Type},
            {"amount", Currency.Type},
            {"isFraud", Int64.Type},
            {"isFlaggedFraud", Int64.Type}
        }
    )
in
    TypedTable
```

---

## 3. Relationship Setup & Refresh Procedure
1. Click **Close & Apply** to load tables into Power BI.
2. Verify relationships in **Model View** matching [docs/powerbi_data_model.md](../docs/powerbi_data_model.md):
   - `Dim_SimulationTime[step]` (`1`) → `Fact_Transactions[step]` (`*`), Single, Active
   - `Dim_Accounts[account_identifier]` (`1`) → `Fact_Transactions[nameOrig]` (`*`), Single, Active
   - `Dim_Accounts[account_identifier]` (`1`) → `Fact_Transactions[nameDest]` (`*`), Single, Inactive
3. Create the `DAX_Measures` table (**Home → Enter Data** or blank calculated table) and add all measures from [powerbi/dax_measures.md](dax_measures.md).
4. **Refresh Procedure:** After loading updated PaySim batches into MySQL via `src/data_loader.py`, click **Home → Refresh** in Power BI Desktop and re-run the checks in [powerbi/dashboard_validation.md](dashboard_validation.md).
