# Power BI Analytical Data Model — Financial Fraud Intelligence

## 1. Model Architecture Overview

The Power BI semantic model uses a clean **star schema** fed directly by curated MySQL 8.0+ views ([sql/10_powerbi_data_source.sql](../sql/10_powerbi_data_source.sql)) from `financial_fraud_db`. Merging `transactions` and `transaction_analytics` 1-to-1 inside `vw_pbi_transactions_fact` eliminates redundant 1-to-1 join overhead in Power BI while keeping fact grain at **one row per `transaction_id`**.

```mermaid
flowchart TB
    TimeDim["Dim_SimulationTime\n(vw_pbi_simulation_time_dim)\nPK: step"] -->|"1 : N (Single)"| Fact["Fact_Transactions\n(vw_pbi_transactions_fact)\nPK: transaction_id"]
    AcctDim["Dim_Accounts\n(vw_pbi_accounts_dim)\nPK: account_identifier"] -->|"1 : N Active (nameOrig)"| Fact
    AcctDim -.->|"1 : N Inactive (nameDest)\nUSERELATIONSHIP"| Fact
    Measures["DAX_Measures\n(Calculated Measures Table)"]
```

---

## 2. Tables & Keys

### 2.1 `Fact_Transactions` (Source: `vw_pbi_transactions_fact`)
- **Grain:** 1 row per transaction (`transaction_id`).
- **Primary Key:** `transaction_id` (`Int64`).
- **Foreign Keys:**
  - `step` → `Dim_SimulationTime[step]`
  - `nameOrig` → `Dim_Accounts[account_identifier]` (Active relationship)
  - `nameDest` → `Dim_Accounts[account_identifier]` (Inactive relationship, activated in DAX via `USERELATIONSHIP` when slicing by destination account metadata)
- **Columns:** All 11 original PaySim columns, all 9 engineered Phase 3 indicators (`transaction_day`, `transaction_hour_proxy`, `origin_balance_change`, `destination_balance_change`, `origin_balance_error`, `destination_balance_error`, `is_high_value_transaction`, `transaction_category`, `fraud_status`), plus SQL-computed investigation flags (`empties_origin_balance_flag`, `non_merchant_balance_inconsistency_flag`, `suspicious_indicator_flag`, `suspicious_indicator_category`, `flagged_status`).

### 2.2 `Dim_SimulationTime` (Source: `vw_pbi_simulation_time_dim`)
- **Justification:** PaySim does not provide wall-clock calendar dates; `step` represents 1 simulation hour. Creating a dedicated `Dim_SimulationTime` table on distinct `(step, transaction_day, transaction_hour_proxy)` values gives slicers and trend charts a clean, non-fabricated simulation time hierarchy (`simulation_day_label` → `simulation_hour_label` → `step`).
- **Primary Key:** `step` (`Int64`, unique).

### 2.3 `Dim_Accounts` (Source: `vw_pbi_accounts_dim`)
- **Primary Key:** `account_identifier` (`Text`, unique) — also retains surrogate `account_id`.
- **Attributes:** `account_role` (`ORIGIN`, `DESTINATION`, `BOTH`), `account_entity_type` (`CUSTOMER`, `MERCHANT`, `OTHER`), `first_seen_step`, `last_seen_step`.
- **No Fabricated PII:** Contains synthetic PaySim identifiers only.

### 2.4 `DAX_Measures` (Dedicated Measures Table)
- Empty disconnected container table holding all DAX KPIs and helper measures (hide the dummy column in Report View so Power BI displays it as a Measures Group).

---

## 3. Relationship Rules (Zero Many-to-Many)

| From Table | From Column | To Table | To Column | Cardinality | Cross-Filter | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `Dim_SimulationTime` | `step` | `Fact_Transactions` | `step` | `1 : *` | Single | Active |
| `Dim_Accounts` | `account_identifier` | `Fact_Transactions` | `nameOrig` | `1 : *` | Single | Active |
| `Dim_Accounts` | `account_identifier` | `Fact_Transactions` | `nameDest` | `1 : *` | Single | Inactive (`USERELATIONSHIP`) |

- **Why single-direction (`1 : *`)?** Prevents ambiguous filter propagation, avoids circular paths, and eliminates costly many-to-many joins across ~6.3M+ PaySim rows.
- **Note on `Fact_Transactions[transaction_day]`:** Keep `transaction_day` hidden on `Fact_Transactions` or slice exclusively via `Dim_SimulationTime[transaction_day]` so all time-series visuals follow one consistent filter path.
