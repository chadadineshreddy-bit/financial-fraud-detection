"""Unit tests for src/data_validation.py."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_validation import (
    check_required_columns,
    load_raw_dataset,
    validate_balance_consistency,
    validate_business_rules,
    validate_data_types,
    validate_duplicates,
    validate_final_dataset,
    validate_fraud_labels,
    validate_missing_values,
    validate_transaction_amounts,
    validate_transaction_types,
)


def _sample_valid_df() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "step": pd.Series([1, 2, 25], dtype="int32"),
            "type": pd.Series(["PAYMENT", "TRANSFER", "CASH_IN"], dtype="category"),
            "amount": pd.Series([100.0, 500.0, 200.0], dtype="float64"),
            "nameOrig": pd.Series(["C1", "C2", "C3"], dtype="string"),
            "oldbalanceOrg": pd.Series([1000.0, 500.0, 100.0], dtype="float64"),
            "newbalanceOrig": pd.Series([900.0, 0.0, 300.0], dtype="float64"),
            "nameDest": pd.Series(["M1", "C9", "C8"], dtype="string"),
            "oldbalanceDest": pd.Series([0.0, 100.0, 400.0], dtype="float64"),
            "newbalanceDest": pd.Series([0.0, 600.0, 200.0], dtype="float64"),
            "isFraud": pd.Series([0, 1, 0], dtype="int8"),
            "isFlaggedFraud": pd.Series([0, 0, 0], dtype="int8"),
        }
    )


class TestDataValidation(unittest.TestCase):
    """Test suite for PaySim validation utilities."""

    def test_load_missing_file_raises_helpful_error(self) -> None:
        with self.assertRaises(FileNotFoundError) as ctx:
            load_raw_dataset("data/raw/non_existent_paysim.csv")
        self.assertIn("kaggle.com/datasets/ealaxi/paysim1", str(ctx.exception))

    def test_check_required_columns(self) -> None:
        df = _sample_valid_df()
        self.assertTrue(check_required_columns(df)["passed"])

        broken = df.drop(columns=["isFraud"])
        res = check_required_columns(broken)
        self.assertFalse(res["passed"])
        self.assertEqual(res["missing_columns"], ["isFraud"])

    def test_validate_missing_values(self) -> None:
        df = _sample_valid_df()
        self.assertTrue(validate_missing_values(df)["passed"])

        df.loc[0, "amount"] = None
        res = validate_missing_values(df)
        self.assertFalse(res["passed"])
        self.assertEqual(res["total_missing_values"], 1)

    def test_validate_duplicates(self) -> None:
        df = _sample_valid_df()
        dup_df = pd.concat([df, df.iloc[[0]]], ignore_index=True)
        res = validate_duplicates(dup_df)
        self.assertFalse(res["passed"])
        self.assertEqual(res["duplicate_count"], 1)

    def test_validate_transaction_amounts(self) -> None:
        df = _sample_valid_df()
        df.loc[0, "amount"] = -10.0
        res = validate_transaction_amounts(df)
        self.assertFalse(res["passed"])
        self.assertEqual(res["negative_amount_count"], 1)

    def test_validate_transaction_types_and_fraud_labels(self) -> None:
        df = _sample_valid_df()
        self.assertTrue(validate_transaction_types(df)["passed"])
        self.assertTrue(validate_fraud_labels(df)["passed"])
        self.assertTrue(validate_data_types(df)["passed"])

        bad_df = df.copy()
        bad_df["type"] = bad_df["type"].astype("string")
        bad_df.loc[0, "type"] = "CRYPTO"
        bad_df.loc[1, "isFraud"] = 2
        self.assertFalse(validate_transaction_types(bad_df)["passed"])
        self.assertFalse(validate_fraud_labels(bad_df)["passed"])

    def test_validate_balance_consistency_merchant_handling(self) -> None:
        df = _sample_valid_df()
        bal = validate_balance_consistency(df)
        self.assertTrue(bal["passed_non_negative_balances"])
        incons = bal["balance_inconsistencies"]
        # Row 0 is merchant M1 (0 -> 0 despite 100 PAYMENT), non-merchant rows match exactly
        self.assertEqual(incons["originator_balance_mismatch_count"], 0)
        self.assertEqual(incons["destination_balance_mismatch_all_count"], 1)
        self.assertEqual(incons["destination_balance_mismatch_non_merchant_count"], 0)
        self.assertEqual(incons["merchant_destination_count"], 1)

    def test_validate_business_rules_and_final_dataset(self) -> None:
        df = _sample_valid_df()
        rules = validate_business_rules(df)
        self.assertEqual(rules["negative_transaction_amounts"], 0)
        self.assertEqual(rules["unexpected_transaction_types"], 0)

        final_no_eng = validate_final_dataset(df, require_engineered_columns=False)
        self.assertTrue(final_no_eng["passed"])

        final_with_eng = validate_final_dataset(df, require_engineered_columns=True)
        self.assertFalse(final_with_eng["passed"])


if __name__ == "__main__":
    unittest.main()
