# Power BI Dashboard Design & Manual Implementation Guide

## 1. Visual System & Theme Application
Apply [powerbi/theme.json](theme.json) via **View → Themes → Browse for themes** before building pages.

- **Canvas Size:** 16:9 (`1280 x 720` or `1600 x 900` for clean high-density KPI grids)
- **Background:** `#101827` | **Card/Visual Surface:** `#1B2638` (`10px` rounded corners, subtle `#26344B` border)
- **Primary Text:** `#FFFFFF` | **Secondary Text:** `#AAB6C5`
- **Semantic Accents:** Fraud = `#EF4444`, Non-Fraud = `#14B8A6`, Primary Accent = `#3B82F6`
- **Design Discipline:** Consistent `12px–16px` grid gaps, no decorative icons/clipart, explicit unit formatting (`#,##0`, `#,##0.00`, `0.0000%`), and informative report-page tooltips.

---

## 2. Page 1: Executive Fraud Overview

**Purpose:** Provide management an executive view of transaction throughput, simulated financial exposure, and channel/time risk.

### Top Slicer Bar
1. **Transaction Type** (`Fact_Transactions[type]`) — Dropdown / Horizontal Tile
2. **Simulation Day** (`Dim_SimulationTime[transaction_day]`) — Between / Dropdown slicer
3. **Fraud Status** (`Fact_Transactions[fraud_status]`) — Tile slicer (`Fraud` / `Non-Fraud`)
4. **High-Value Status** (`Fact_Transactions[is_high_value_transaction]`) — Dropdown (`0` / `1`)

### KPI Card Row (8 Cards)
1. `[Total Transactions]` (`#,##0`)
2. `[Total Transaction Value]` (`#,##0.00`)
3. `[Fraud Transactions]` (`#,##0`, red `#EF4444` accent bar)
4. `[Fraud Rate]` (`0.0000%`)
5. `[Total Fraudulent Amount]` (`#,##0.00`, red `#EF4444` accent)
6. `[Average Transaction Amount]` (`#,##0.00`)
7. `[High-Value Transactions]` (`#,##0`)
8. `[Flagged Transactions]` (`#,##0`)

### Visual Grid (6 Visuals)
1. **Transaction Volume Over Simulation Time:** Line chart — Axis: `Dim_SimulationTime[step]`, Values: `[Total Transactions]`.
2. **Fraud vs. Non-Fraud Transactions:** Clustered bar or Donut chart — Legend: `Fact_Transactions[fraud_status]` (`#EF4444` vs `#14B8A6`), Values: `[Total Transactions]`.
3. **Transaction Value by Transaction Type:** Horizontal bar chart — Y-axis: `Fact_Transactions[type]`, X-axis: `[Total Transaction Value]` (sorted descending).
4. **Fraud Rate by Transaction Type:** Horizontal bar chart — Y-axis: `Fact_Transactions[type]`, X-axis: `[Fraud Rate]` (shows rate concentration clearly).
5. **Daily Transaction Trend:** Line/Area chart — X-axis: `Dim_SimulationTime[transaction_day]`, Y-axis: `[Total Transactions]`.
6. **Fraudulent Transaction Value Trend:** Line chart — X-axis: `Dim_SimulationTime[transaction_day]`, Y-axis: `[Total Fraudulent Amount]` (`#EF4444`).

---

## 3. Page 2: Fraud Investigation

**Purpose:** Support fraud analysts in triaging suspicious indicators, evaluating balance anomalies, and inspecting individual transactions while **distinguishing simulated `isFraud` labels from rule-based suspicious indicators**.

### KPI Card Row (5 Cards)
1. `[Fraud Transactions]`
2. `[Suspicious Transactions]` (explicit subtitle: *"Rule-Based Triage Queue — Not Confirmed Fraud"*)
3. `[High-Value Fraud Count]`
4. `[Transactions Emptying Origin Balance]`
5. `[Total Fraudulent Amount]`

### Visual Grid (6 Visuals + Investigation Table)
1. **Fraud by Transaction Type:** Clustered bar chart — `Fact_Transactions[type]` vs `[Fraud Transactions]` and `[Total Fraudulent Amount]`.
2. **Fraud Amount Distribution:** Column chart / histogram (binned `Fact_Transactions[amount]` or `transaction_category` split) filtered to `isFraud = 1`.
3. **High-Value Transaction Analysis:** Clustered column chart — `Fact_Transactions[is_high_value_transaction]` vs `[Fraud Rate]` & `[Total Transactions]`.
4. **Balance Inconsistency Analysis:** Horizontal bar chart — `Fact_Transactions[non_merchant_balance_inconsistency_flag]` vs `[Fraud Transactions]` and `[Non-Fraud Transactions]`.
5. **Top Accounts by Labelled Fraudulent Activity:** Horizontal bar chart — `Fact_Transactions[nameOrig]` (Top N = 10 by `[Fraud Transactions]`, sorted descending).
6. **Suspicious Indicators by Category:** Horizontal bar chart — `Fact_Transactions[suspicious_indicator_category]` vs `[Suspicious Transactions]` & `[Fraud Transactions]`.

### Detailed Transaction Investigation Table (Bottom Full-Width Table)
Columns:
- `Fact_Transactions[transaction_id]`
- `Fact_Transactions[step]`
- `Fact_Transactions[type]`
- `Fact_Transactions[amount]`
- `Fact_Transactions[nameOrig]`
- `Fact_Transactions[nameDest]`
- `Fact_Transactions[fraud_status]` *(Dataset simulated label)*
- `Fact_Transactions[flagged_status]` *(Legacy rule flag)*
- `Fact_Transactions[suspicious_indicator_category]` *(Rule-based investigation signal)*

**Conditional Formatting Rules:**
- Background/font pill on `fraud_status`: `#EF4444` when `"Fraud"`, `#14B8A6` when `"Non-Fraud"`.
- Data bar on `amount` using `#3B82F6`.
- Background highlight (`#F59E0B` subtle tint) on `suspicious_indicator_category` when not `"No Primary Risk Signal"` so analysts see rule hits even when `fraud_status = "Non-Fraud"`.

---

## 4. Page 3: Transaction Intelligence

**Purpose:** Analyze channel utilization, simulation time rhythms, and synthetic origin/destination account behaviors.

### KPI Card Row (5 Cards)
1. `[Total Transactions]`
2. `[Average Transaction Amount]`
3. `[Total Origin Accounts]`
4. `[Total Destination Accounts]`
5. `[High-Value Transactions]`

### Visual Grid (7 Visuals)
1. **Transaction Count by Type:** Horizontal bar chart — `type` vs `[Total Transactions]`.
2. **Transaction Value by Type:** Horizontal bar chart — `type` vs `[Total Transaction Value]`.
3. **Transaction Volume by Simulation Hour:** Line/Column chart — `Dim_SimulationTime[transaction_hour_proxy]` (0–23) vs `[Total Transactions]`.
4. **Daily Transaction Trends:** Line chart — `Dim_SimulationTime[transaction_day]` vs `[Total Transactions]` and `[Total Transaction Value]` (secondary axis).
5. **Origin vs. Destination Account Activity:** Clustered column chart — `Dim_Accounts[account_role]` (`ORIGIN`, `DESTINATION`, `BOTH`) vs `COUNTROWS(Dim_Accounts)`.
6. **Top Accounts by Transaction Volume:** Horizontal bar chart — `Fact_Transactions[nameDest]` (Top N = 10 by `[Total Transactions]`).
7. **Transaction Amount Distribution:** Column chart using Power BI numeric parameter/binned `amount` buckets (`<1K`, `1K-10K`, `10K-100K`, `100K-1M`, `>1M`) vs `[Total Transactions]`.

---

## 5. Tooltips & Drill-Through Setup
- **Custom Tooltip Page (`Tooltip_ChannelRisk`):** Set Page Size → Tooltip; display `[Total Transactions]`, `[Fraud Transactions]`, `[Fraud Rate]`, `[Total Fraudulent Amount]`, and `[Average Fraud Amount]`. Attach to channel and daily visuals on Pages 1–3.
- **Drill-Through (`Page 2: Fraud Investigation`):** Add `Fact_Transactions[type]` and `Dim_SimulationTime[transaction_day]` as Drill-Through fields so management can right-click any suspicious spike on Page 1 and jump straight to the underlying transactions on Page 2.
- **Screenshot Capture Location:** Save exported `.png` captures of Pages 1, 2, and 3 into `screenshots/powerbi/` once built in Power BI Desktop.
