# Excel Analytical Workbooks

This folder is reserved for Microsoft Excel workbooks (`.xlsx`) used for financial reconciliation, pivot-table profiling, and threshold sensitivity analysis.

## Planned Excel Deliverables

1. **SQL-to-Excel Reconciliation Workbook:** Cross-check transaction counts, total monetary sums, and simulated fraud totals against MySQL outputs.
2. **KPI & Channel Risk Pivot Summary:** Pivot tables slicing transaction volume, exposure, and average transaction size by `type` and `isFraud`.
3. **Alert Threshold Sensitivity Sheet:** Scenario table testing candidate amount thresholds against simulated fraud capture vs. operational alert volume.

> **Integrity Rule:** All Excel tables will be populated exclusively from verified Phase 2/3 SQL and Python outputs—never fabricated figures.
