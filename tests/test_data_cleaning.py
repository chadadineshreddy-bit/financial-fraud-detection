"""Unit tests for src/data_cleaning.py."""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_cleaning import (
    analyze_outliers,
    clean_column_types,
    create_analytical_features,
    handle_missing_values,
    remove_confirmed_duplicates,
    run_cleaning_pipeline,
    save_processed_data,
)
from src.data_validation import validate_final_dataset


def _sample_raw_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "step": [1, 25, 25, 30],
            "type": ["payment", "TRANSFER", "CASH_IN", "CASH_OUT"],
            "amount": [100.0, 500.0, 250.0, 10000.0],
            "nameOrig": [" C1 ", "C2", "C3", "C4"],
            "oldbalanceOrg": [1000.0, 500.0, 100.0, 10000.0],
            "newbalanceOrig": [900.0, 0.0, 350.0, 0.0],
            "nameDest": ["M1", "C9", "C8", "C7"],
            "oldbalanceDest": [0.0, 100.0, 500.0, 200.0],
            "newbalanceDest": [0.0, 600.0, 250.0, 10200.0],
            "isFraud": [0, 1, 0, 1],
            "isFlaggedFraud": [0, 0, 0, 0],
        }
    )


class TestDataCleaning(unittest.TestCase):
    """Test suite for PaySim data cleaning and feature engineering."""

    def test_handle_missing_values_does_not_fill_balances_with_zero(self) -> None:
        df = _sample_raw_df()
        df.loc[0, "oldbalanceDest"] = None
        df.loc[3, "amount"] = None

        cleaned, summary = handle_missing_values(df, drop_critical_nulls=True)
        # Row 3 (missing critical 'amount') dropped; row 0 balance null preserved (not replaced by 0)
        self.assertEqual(summary["rows_dropped_for_critical_nulls"], 1)
        self.assertEqual(len(cleaned), 3)
        self.assertTrue(pd.isna(cleaned.loc[0, "oldbalanceDest"]))

    def test_remove_confirmed_duplicates_only_exact_rows(self) -> None:
        df = _sample_raw_df()
        dup_df = pd.concat([df, df.iloc[[1]]], ignore_index=True)

        cleaned, summary = remove_confirmed_duplicates(dup_df)
        self.assertEqual(summary["original_row_count"], 5)
        self.assertEqual(summary["duplicate_count"], 1)
        self.assertEqual(summary["rows_removed"], 1)
        self.assertEqual(summary["final_row_count"], 4)
        self.assertEqual(len(cleaned), 4)

    def test_clean_column_types_and_invalid_label_guard(self) -> None:
        df = _sample_raw_df()
        typed = clean_column_types(df)
        self.assertEqual(str(typed["step"].dtype), "int32")
        self.assertEqual(str(typed["isFraud"].dtype), "int8")
        self.assertEqual(typed.loc[0, "type"], "PAYMENT")
        self.assertEqual(typed.loc[0, "nameOrig"], "C1")

        bad = df.copy()
        bad.loc[0, "isFraud"] = 9
        with self.assertRaises(ValueError):
            clean_column_types(bad)

    def test_analyze_outliers_retains_records(self) -> None:
        df = _sample_raw_df()
        report = analyze_outliers(df, column="amount")
        self.assertFalse(report["outliers_removed"])
        self.assertIn("upper_fence", report)
        self.assertIn("p95", report["percentiles"])

    def test_create_analytical_features_preserves_labels_and_math(self) -> None:
        df = clean_column_types(_sample_raw_df())
        featured, meta = create_analytical_features(df, high_value_quantile=0.95)

        self.assertEqual(len(meta["engineered_columns"]), 9)
        # Original fraud labels intact
        self.assertEqual(featured["isFraud"].tolist(), [0, 1, 0, 1])
        self.assertEqual(featured["fraud_status"].tolist(), ["Non-Fraud", "Fraud", "Non-Fraud", "Fraud"])

        # Step 1 -> day 1, hour_proxy 0; Step 25 -> day 2, hour_proxy 0
        self.assertEqual(featured.loc[0, "transaction_day"], 1)
        self.assertEqual(featured.loc[0, "transaction_hour_proxy"], 0)
        self.assertEqual(featured.loc[1, "transaction_day"], 2)
        self.assertEqual(featured.loc[1, "transaction_hour_proxy"], 0)

        # Balance error checks (0 for exact CASH_IN and TRANSFER rows)
        self.assertAlmostEqual(float(featured.loc[1, "origin_balance_error"]), 0.0)
        self.assertAlmostEqual(float(featured.loc[2, "origin_balance_error"]), 0.0)
        self.assertAlmostEqual(float(featured.loc[2, "destination_balance_error"]), 0.0)

        final_val = validate_final_dataset(featured, require_engineered_columns=True)
        self.assertTrue(final_val["passed"])

    def test_save_processed_data_blocks_raw_dir_and_writes_outputs(self) -> None:
        df = clean_column_types(_sample_raw_df())
        featured, _ = create_analytical_features(df)

        with self.assertRaises(ValueError):
            save_processed_data(featured, output_dir=Path("data/raw"))

        with tempfile.TemporaryDirectory() as tmpdir:
            saved = save_processed_data(
                featured,
                output_dir=Path(tmpdir) / "processed",
                quality_report_df=pd.DataFrame([{"check": "ok", "value": "0"}]),
                cleaning_summary_df=pd.DataFrame([{"metric": "rows", "value": 4}]),
            )
            for path in saved.values():
                self.assertTrue(path.is_file())

    def test_run_cleaning_pipeline_end_to_end_on_temp_csv(self) -> None:
        df = _sample_raw_df()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp_root = Path(tmpdir)
            raw_csv = tmp_root / "sample_raw.csv"
            out_dir = tmp_root / "processed"
            df.to_csv(raw_csv, index=False)

            result = run_cleaning_pipeline(raw_path=raw_csv, output_dir=out_dir)
            self.assertTrue(result["final_validation"]["passed"])
            self.assertTrue((out_dir / "cleaned_transactions.csv").is_file())
            self.assertTrue((out_dir / "data_quality_report.csv").is_file())
            self.assertTrue((out_dir / "data_cleaning_summary.csv").is_file())


if __name__ == "__main__":
    unittest.main()
