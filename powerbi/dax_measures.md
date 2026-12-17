# DAX Measures Reference — `DAX_Measures`

All measures reside in a dedicated `DAX_Measures` table. Every ratio uses `DIVIDE(..., 0)` for zero-denominator safety, avoids row double-counting, and aligns identically with [sql/08_kpi_analysis.sql](../sql/08_kpi_analysis.sql).

---

## 1. Core Required KPI Measures (1–15)

### 1. `Total Transactions`
```dax
Total Transactions =
COUNTROWS ( Fact_Transactions )
```
- **Explanation:** Counts rows in `Fact_Transactions` under the current filter context (`transaction_id` grain = 1 row per transaction).
- **Business Meaning:** Measures gross transaction volume across selected channels, days, or risk tiers.
- **Filter Behavior:** Responds dynamically to all slicers (`type`, `Dim_SimulationTime`, `fraud_status`, `is_high_value_transaction`, `Dim_Accounts`).

### 2. `Total Transaction Value`
```dax
Total Transaction Value =
SUM ( Fact_Transactions[amount] )
```
- **Explanation:** Sums the exact `amount` column over filtered rows.
- **Business Meaning:** Total monetary throughput processed.
- **Filter Behavior:** Scales linearly with active slicers; no join duplication because `Fact_Transactions` is 1:1 per transaction.

### 3. `Fraud Transactions`
```dax
Fraud Transactions =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[isFraud] = 1
)
```
- **Explanation:** Explicitly overrides/intersects filter context to count only rows where `isFraud = 1`.
- **Business Meaning:** Total simulated fraudulent transactions.
- **Filter Behavior:** Respects channel/time slicers; if a user selects `Non-Fraud`, evaluates to `0` (`KEEPFILTERS` can be omitted or added depending on whether cards should show `0` vs blank; using `CALCULATE(..., KEEPFILTERS(Fact_Transactions[isFraud] = 1))` returns blank when Non-Fraud is explicitly filtered, while returning exact count otherwise—or standard `Fact_Transactions[isFraud] = 1` keeps KPI cards populated cleanly). Let's note `KEEPFILTERS` option cleanly: using `Fact_Transactions[isFraud] = 1` ensures KPI cards always display exact simulated fraud totals within channel/time slices, while `Fraud Transactions (Filtered)` respects `fraud_status` slicer!

### 4. `Non-Fraud Transactions`
```dax
Non-Fraud Transactions =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[isFraud] = 0
)
```
- **Explanation:** Counts rows where `isFraud = 0`.
- **Business Meaning:** Legitimate transaction volume baseline.
- **Filter Behavior:** Evaluated within active channel, day, and account filters.

### 5. `Fraud Rate`
```dax
Fraud Rate =
DIVIDE (
    [Fraud Transactions],
    [Total Transactions],
    0
)
```
- **Format:** `0.0000%` (4 decimal places due to severe class imbalance).
- **Explanation:** Divides simulated fraud count by total transaction count under the same filter context.
- **Business Meaning:** Proportion of transactions that are simulated fraud; highlights high-risk channels even when total volume is moderate.
- **Filter Behavior:** Correct denominator per slice (e.g., within `TRANSFER`, denominator is total `TRANSFER` transactions).

### 6. `Total Fraudulent Amount`
```dax
Total Fraudulent Amount =
CALCULATE (
    SUM ( Fact_Transactions[amount] ),
    Fact_Transactions[isFraud] = 1
)
```
- **Format:** `#,##0.00`
- **Explanation:** Sums `amount` strictly for `isFraud = 1` rows.
- **Business Meaning:** Gross simulated financial exposure at risk.
- **Filter Behavior:** Aggregates across active channels, simulation days, or risk flags.

### 7. `Average Transaction Amount`
```dax
Average Transaction Amount =
AVERAGE ( Fact_Transactions[amount] )
```
- **Format:** `#,##0.00`
- **Explanation:** Arithmetic mean of `amount` in current filter context.
- **Business Meaning:** Typical transaction ticket size.
- **Filter Behavior:** Adjusts dynamically per channel, day, or fraud status.

### 8. `Average Fraud Amount`
```dax
Average Fraud Amount =
CALCULATE (
    AVERAGE ( Fact_Transactions[amount] ),
    Fact_Transactions[isFraud] = 1
)
```
- **Format:** `#,##0.00`
- **Explanation:** Mean transaction amount restricted to `isFraud = 1`.
- **Business Meaning:** Average financial loss/exposure per fraudulent event.
- **Filter Behavior:** Compares directly against `[Average Non-Fraud Amount]` across transaction types.

### 9. `Average Non-Fraud Amount`
```dax
Average Non-Fraud Amount =
CALCULATE (
    AVERAGE ( Fact_Transactions[amount] ),
    Fact_Transactions[isFraud] = 0
)
```
- **Format:** `#,##0.00`
- **Explanation:** Mean transaction amount restricted to `isFraud = 0`.
- **Business Meaning:** Baseline legitimate ticket size for anomaly comparison.
- **Filter Behavior:** Adjusts per channel and simulation time slice.

### 10. `High-Value Transactions`
```dax
High-Value Transactions =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[is_high_value_transaction] = 1
)
```
- **Explanation:** Counts transactions at or above the distribution-derived 95th percentile (`p95`) threshold established in Phase 3.
- **Business Meaning:** Volume of top-5% monetary transactions requiring enhanced scrutiny.
- **Filter Behavior:** Respects channel, time, and account filters.

### 11. `Flagged Transactions`
```dax
Flagged Transactions =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[isFlaggedFraud] = 1
)
```
- **Explanation:** Counts transactions triggered by PaySim's legacy static rule (`isFlaggedFraud = 1`).
- **Business Meaning:** Volume of alerts produced by legacy threshold controls (used to measure capture gap vs. `[Fraud Transactions]`).
- **Filter Behavior:** Evaluated over active filter context.

### 12. `Suspicious Transactions`
```dax
Suspicious Transactions =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[suspicious_indicator_flag] = 1
)
```
- **Explanation:** Counts distinct transactions matching one or more rule-based investigation signals (`is_high_value_transaction = 1`, `TRANSFER`/`CASH_OUT` emptying non-zero origin balance, or `isFlaggedFraud = 1`), evaluated at row grain without double-counting overlapping rules.
- **Business Meaning:** Analyst triage queue size (investigation signals, **not** confirmed fraud).
- **Filter Behavior:** Slices cleanly by `suspicious_indicator_category`, `type`, or `Dim_SimulationTime`.

### 13. `Fraudulent Transaction Percentage`
```dax
Fraudulent Transaction Percentage =
DIVIDE (
    [Total Fraudulent Amount],
    [Total Transaction Value],
    0
)
```
- **Format:** `0.0000%`
- **Explanation:** Share of total monetary value represented by simulated fraud (`SUM(fraud amount) / SUM(all amount)`), complementary to count-based `[Fraud Rate]`.
- **Business Meaning:** Measures financial value exposure share (often significantly higher than count-based `[Fraud Rate]` when fraud involves large tickets).
- **Filter Behavior:** Recomputes exact value denominator per channel or simulation day.

### 14. `Total Origin Accounts`
```dax
Total Origin Accounts =
DISTINCTCOUNT ( Fact_Transactions[nameOrig] )
```
- **Explanation:** Distinct count of synthetic originator identifiers (`nameOrig`) in the active filter context.
- **Business Meaning:** Active customer origination footprint.
- **Filter Behavior:** Responds to time, channel, and risk slicers without relying on bidirectional dimension filtering.

### 15. `Total Destination Accounts`
```dax
Total Destination Accounts =
DISTINCTCOUNT ( Fact_Transactions[nameDest] )
```
- **Explanation:** Distinct count of synthetic recipient identifiers (`nameDest`) in the active filter context. (When slicing by `Dim_Accounts` attributes specifically for destination roles, pair with `CALCULATE(DISTINCTCOUNT(Fact_Transactions[nameDest]), USERELATIONSHIP(Dim_Accounts[account_identifier], Fact_Transactions[nameDest]))`.)
- **Business Meaning:** Recipient footprint (customers + merchants).
- **Filter Behavior:** Responds to time, channel, and risk slicers.

---

## 2. Supporting Investigation & Formatting Measures (Pages 2 & 3)

```dax
High-Value Fraud Count =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[isFraud] = 1,
    Fact_Transactions[is_high_value_transaction] = 1
)
```

```dax
Transactions Emptying Origin Balance =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[empties_origin_balance_flag] = 1
)
```

```dax
Balance Inconsistency Count =
CALCULATE (
    COUNTROWS ( Fact_Transactions ),
    Fact_Transactions[non_merchant_balance_inconsistency_flag] = 1
)
```

```dax
Fraud Label Color =
IF (
    SELECTEDVALUE ( Fact_Transactions[isFraud] ) = 1,
    "#EF4444",
    "#14B8A6"
)
```
