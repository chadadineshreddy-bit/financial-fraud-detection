"""Reusable data validation utilities for PaySim financial transaction data.

Provides schema, completeness, duplicate, data type, amount, business-rule,
fraud label, balance consistency, and final dataset validation functions without
mutating the input DataFrame.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd

EXPECTED_FILENAME = "PS_20174392719_1491204439457_log.csv"
KAGGLE_DATASET_URL = "https://www.kaggle.com/datasets/ealaxi/paysim1"

REQUIRED_COLUMNS: tuple[str, ...] = (
    "step",
    "type",
    "amount",
    "nameOrig",
    "oldbalanceOrg",
    "newbalanceOrig",
    "nameDest",
    "oldbalanceDest",
    "newbalanceDest",
    "isFraud",
    "isFlaggedFraud",
)

NUMERICAL_COLUMNS: tuple[str, ...] = (
    "step",
    "amount",
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
)

BALANCE_COLUMNS: tuple[str, ...] = (
    "oldbalanceOrg",
    "newbalanceOrig",
    "oldbalanceDest",
    "newbalanceDest",
)

CATEGORICAL_COLUMNS: tuple[str, ...] = (
    "type",
    "nameOrig",
    "nameDest",
)

ENGINEERED_COLUMNS: tuple[str, ...] = (
    "transaction_hour_proxy",
    "transaction_day",
    "origin_balance_change",
    "destination_balance_change",
    "origin_balance_error",
    "destination_balance_error",
    "is_high_value_transaction",
    "transaction_category",
    "fraud_status",
)

VALID_TRANSACTION_TYPES: frozenset[str] = frozenset(
    {"CASH_IN", "CASH_OUT", "DEBIT", "PAYMENT", "TRANSFER"}
)

VALID_BINARY_LABELS: frozenset[int] = frozenset({0, 1})

# Efficient dtypes for reading the large PaySim CSV safely into memory
PAYSIM_DTYPES: dict[str, str] = {
    "step": "int32",
    "type": "category",
    "amount": "float64",
    "nameOrig": "string",
    "oldbalanceOrg": "float64",
    "newbalanceOrig": "float64",
    "nameDest": "string",
    "oldbalanceDest": "float64",
    "newbalanceDest": "float64",
    "isFraud": "int8",
    "isFlaggedFraud": "int8",
}


def load_raw_dataset(
    file_path: str | Path,
    use_optimized_dtypes: bool = True,
    nrows: int | None = None,
) -> pd.DataFrame:
    """Load the raw PaySim CSV file with clear missing-file guidance.

    Args:
        file_path: Relative or absolute path to the PaySim CSV file.
        use_optimized_dtypes: Whether to apply memory-efficient PaySim dtypes.
        nrows: Optional row limit for quick inspection or sampling.

    Returns:
        Loaded Pandas DataFrame.

    Raises:
        FileNotFoundError: If the CSV file does not exist at ``file_path``.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Dataset file not found at '{path}'.\n"
            f"Please download the PaySim dataset from Kaggle ({KAGGLE_DATASET_URL}),\n"
            f"extract '{EXPECTED_FILENAME}', and place it inside 'data/raw/'."
        )

    read_kwargs: dict[str, Any] = {"nrows": nrows}
    if use_optimized_dtypes:
        try:
            return pd.read_csv(path, dtype=PAYSIM_DTYPES, **read_kwargs)
        except (ValueError, TypeError):
            return pd.read_csv(path, **read_kwargs)

    return pd.read_csv(path, **read_kwargs)


def check_required_columns(
    df: pd.DataFrame,
    required_columns: Iterable[str] = REQUIRED_COLUMNS,
) -> dict[str, Any]:
    """Check whether all expected columns are present in the DataFrame."""
    expected = list(required_columns)
    actual = list(df.columns)
    missing = [col for col in expected if col not in actual]
    extra = [col for col in actual if col not in expected]

    return {
        "passed": len(missing) == 0,
        "expected_count": len(expected),
        "actual_count": len(actual),
        "missing_columns": missing,
        "extra_columns": extra,
    }


def check_missing_values(df: pd.DataFrame) -> dict[str, Any]:
    """Count missing (NULL/NaN) values per column and overall, with percentages."""
    total_rows = int(len(df))
    null_counts = df.isna().sum().to_dict()
    clean_counts = {str(k): int(v) for k, v in null_counts.items()}
    per_column_pct = {
        k: round((v / total_rows * 100.0), 6) if total_rows > 0 else 0.0
        for k, v in clean_counts.items()
    }
    total_missing = int(sum(clean_counts.values()))
    columns_with_nulls = {k: v for k, v in clean_counts.items() if v > 0}

    return {
        "passed": total_missing == 0,
        "total_rows": total_rows,
        "total_missing_values": total_missing,
        "columns_with_missing": columns_with_nulls,
        "per_column_missing": clean_counts,
        "per_column_missing_percentage": per_column_pct,
    }


def validate_missing_values(df: pd.DataFrame) -> dict[str, Any]:
    """Alias for ``check_missing_values`` providing detailed missing-value audit."""
    return check_missing_values(df)


def check_duplicate_records(df: pd.DataFrame) -> dict[str, Any]:
    """Count exact duplicate rows in the DataFrame without modifying it."""
    total_rows = int(len(df))
    duplicate_count = int(df.duplicated().sum())
    duplicate_pct = (duplicate_count / total_rows * 100.0) if total_rows > 0 else 0.0

    return {
        "passed": duplicate_count == 0,
        "total_rows": total_rows,
        "duplicate_count": duplicate_count,
        "duplicate_percentage": round(duplicate_pct, 6),
    }


def validate_duplicates(
    df: pd.DataFrame,
    subset: list[str] | None = None,
) -> dict[str, Any]:
    """Validate exact duplicates and optional business-key duplicate candidates."""
    exact_report = check_duplicate_records(df)
    total_rows = exact_report["total_rows"]

    candidate_cols = subset or [
        col
        for col in ("step", "type", "amount", "nameOrig", "nameDest")
        if col in df.columns
    ]
    if candidate_cols:
        subset_dup_count = int(df.duplicated(subset=candidate_cols).sum())
        subset_dup_pct = (subset_dup_count / total_rows * 100.0) if total_rows > 0 else 0.0
    else:
        subset_dup_count = 0
        subset_dup_pct = 0.0

    exact_report["subset_columns"] = candidate_cols
    exact_report["subset_duplicate_count"] = subset_dup_count
    exact_report["subset_duplicate_percentage"] = round(subset_dup_pct, 6)
    return exact_report


def validate_data_types(df: pd.DataFrame) -> dict[str, Any]:
    """Validate expected numerical, binary-label, and categorical/string dtypes."""
    checks: dict[str, Any] = {}
    all_passed = True

    for col in NUMERICAL_COLUMNS + ("isFraud", "isFlaggedFraud"):
        if col not in df.columns:
            checks[col] = {"present": False, "expected": "numeric", "passed": False}
            all_passed = False
            continue
        is_num = bool(pd.api.types.is_numeric_dtype(df[col]))
        if not is_num:
            all_passed = False
        checks[col] = {
            "present": True,
            "dtype": str(df[col].dtype),
            "expected": "numeric",
            "passed": is_num,
        }

    for col in CATEGORICAL_COLUMNS:
        if col not in df.columns:
            checks[col] = {"present": False, "expected": "categorical/string", "passed": False}
            all_passed = False
            continue
        dtype = df[col].dtype
        is_cat_or_str = bool(
            isinstance(dtype, pd.CategoricalDtype)
            or pd.api.types.is_string_dtype(dtype)
            or pd.api.types.is_object_dtype(dtype)
        )
        if not is_cat_or_str:
            all_passed = False
        checks[col] = {
            "present": True,
            "dtype": str(dtype),
            "expected": "categorical/string",
            "passed": is_cat_or_str,
        }

    return {"passed": all_passed, "columns": checks}


def validate_numerical_columns(
    df: pd.DataFrame,
    numerical_columns: Iterable[str] = NUMERICAL_COLUMNS,
) -> dict[str, Any]:
    """Validate numeric data types, finiteness, and non-negative value constraints."""
    results: dict[str, Any] = {}
    all_passed = True

    for col in numerical_columns:
        if col not in df.columns:
            results[col] = {"present": False, "passed": False}
            all_passed = False
            continue

        series = df[col]
        is_numeric = bool(pd.api.types.is_numeric_dtype(series))

        if not is_numeric:
            coerced = pd.to_numeric(series, errors="coerce")
            non_numeric_count = int(coerced.isna().sum() - series.isna().sum())
            numeric_series = coerced
        else:
            non_numeric_count = 0
            numeric_series = series

        inf_count = int(
            np.isinf(numeric_series.to_numpy(dtype="float64", na_value=np.nan)).sum()
        )
        negative_count = int((numeric_series < 0).sum())
        zero_count = int((numeric_series == 0).sum())

        col_passed = (
            is_numeric and non_numeric_count == 0 and inf_count == 0 and negative_count == 0
        )
        if col == "step":
            below_one_count = int((numeric_series < 1).sum())
            col_passed = col_passed and below_one_count == 0
        else:
            below_one_count = None

        if not col_passed:
            all_passed = False

        col_report: dict[str, Any] = {
            "present": True,
            "dtype": str(series.dtype),
            "is_numeric_dtype": is_numeric,
            "non_numeric_values": non_numeric_count,
            "infinite_values": inf_count,
            "negative_values": negative_count,
            "zero_values": zero_count,
            "passed": col_passed,
        }
        if below_one_count is not None:
            col_report["below_one_values"] = below_one_count

        results[col] = col_report

    return {
        "passed": all_passed,
        "columns": results,
    }


def validate_transaction_amounts(
    df: pd.DataFrame,
    amount_col: str = "amount",
) -> dict[str, Any]:
    """Validate transaction amounts for missing, non-finite, negative, and zero values."""
    if amount_col not in df.columns:
        return {"passed": False, "column_present": False}

    series = pd.to_numeric(df[amount_col], errors="coerce")
    null_or_non_numeric = int(series.isna().sum())
    inf_count = int(np.isinf(series.to_numpy(dtype="float64", na_value=np.nan)).sum())
    negative_count = int((series < 0).sum())
    zero_count = int((series == 0).sum())

    passed = null_or_non_numeric == 0 and inf_count == 0 and negative_count == 0

    return {
        "passed": passed,
        "column_present": True,
        "null_or_non_numeric_count": null_or_non_numeric,
        "infinite_count": inf_count,
        "negative_amount_count": negative_count,
        "zero_amount_count": zero_count,
        "min_amount": float(series.min()) if len(series) > 0 else None,
        "max_amount": float(series.max()) if len(series) > 0 else None,
    }


def validate_transaction_types(
    df: pd.DataFrame,
    column: str = "type",
    valid_types: Iterable[str] = VALID_TRANSACTION_TYPES,
) -> dict[str, Any]:
    """Validate that all transaction types belong to the expected PaySim domain."""
    if column not in df.columns:
        return {
            "passed": False,
            "column_present": False,
            "invalid_types": [],
            "invalid_row_count": 0,
            "type_counts": {},
        }

    allowed = set(valid_types)
    series_str = df[column].astype("string").str.strip()
    observed_counts = {
        str(k): int(v) for k, v in series_str.value_counts(dropna=False).to_dict().items()
    }
    invalid_mask = ~series_str.isin(allowed) | series_str.isna()
    invalid_row_count = int(invalid_mask.sum())
    invalid_types = sorted(
        {str(val) for val in series_str[invalid_mask].dropna().unique().tolist()}
    )

    return {
        "passed": invalid_row_count == 0,
        "column_present": True,
        "allowed_types": sorted(allowed),
        "invalid_types": invalid_types,
        "invalid_row_count": invalid_row_count,
        "type_counts": observed_counts,
    }


def validate_fraud_labels(
    df: pd.DataFrame,
    label_columns: Iterable[str] = ("isFraud", "isFlaggedFraud"),
) -> dict[str, Any]:
    """Validate binary fraud indicator columns ({0, 1}) and summarize counts."""
    results: dict[str, Any] = {}
    all_passed = True

    for col in label_columns:
        if col not in df.columns:
            results[col] = {"present": False, "passed": False}
            all_passed = False
            continue

        series = df[col]
        null_count = int(series.isna().sum())
        numeric_series = pd.to_numeric(series, errors="coerce")
        invalid_mask = numeric_series.isna() | ~numeric_series.isin(VALID_BINARY_LABELS)
        invalid_count = int(invalid_mask.sum())

        value_counts = {
            str(k): int(v)
            for k, v in series.value_counts(dropna=False).to_dict().items()
        }
        col_passed = null_count == 0 and invalid_count == 0
        if not col_passed:
            all_passed = False

        results[col] = {
            "present": True,
            "dtype": str(series.dtype),
            "null_count": null_count,
            "invalid_value_count": invalid_count,
            "value_counts": value_counts,
            "passed": col_passed,
        }

    return {
        "passed": all_passed,
        "columns": results,
    }


def check_balance_inconsistencies(
    df: pd.DataFrame,
    tolerance: float = 1e-2,
) -> dict[str, Any]:
    """Measure originator and destination balance equation discrepancies.

    Note: In PaySim, discrepancies are known simulation artifacts (for example,
    merchant destination accounts starting with 'M' do not track balances). This
    function reports counts without treating simulation artifacts as hard schema failures.
    """
    required = {
        "type",
        "amount",
        "oldbalanceOrg",
        "newbalanceOrig",
        "nameDest",
        "oldbalanceDest",
        "newbalanceDest",
    }
    if not required.issubset(df.columns):
        return {
            "checked": False,
            "reason": "Missing columns required for balance reconciliation.",
        }

    tx_type = df["type"].astype("string")
    is_cash_in = tx_type == "CASH_IN"

    expected_orig = np.where(
        is_cash_in,
        df["oldbalanceOrg"] + df["amount"],
        df["oldbalanceOrg"] - df["amount"],
    )
    orig_mismatch = np.abs(expected_orig - df["newbalanceOrig"]) > tolerance

    is_merchant_dest = df["nameDest"].astype("string").str.startswith("M", na=False)
    expected_dest = np.where(
        is_cash_in,
        df["oldbalanceDest"] - df["amount"],
        df["oldbalanceDest"] + df["amount"],
    )
    dest_mismatch_all = np.abs(expected_dest - df["newbalanceDest"]) > tolerance
    dest_mismatch_non_merchant = dest_mismatch_all & (~is_merchant_dest)

    return {
        "checked": True,
        "tolerance": tolerance,
        "originator_balance_mismatch_count": int(orig_mismatch.sum()),
        "destination_balance_mismatch_all_count": int(dest_mismatch_all.sum()),
        "destination_balance_mismatch_non_merchant_count": int(
            dest_mismatch_non_merchant.sum()
        ),
        "merchant_destination_count": int(is_merchant_dest.sum()),
    }


def validate_balance_consistency(
    df: pd.DataFrame,
    tolerance: float = 1e-2,
) -> dict[str, Any]:
    """Validate negative balances and measure PaySim balance equation discrepancies."""
    neg_balances: dict[str, int] = {}
    for col in BALANCE_COLUMNS:
        if col in df.columns:
            neg_balances[col] = int((pd.to_numeric(df[col], errors="coerce") < 0).sum())
        else:
            neg_balances[col] = -1

    inconsistencies = check_balance_inconsistencies(df, tolerance=tolerance)
    no_negative_balances = all(v == 0 for v in neg_balances.values())

    return {
        "passed_non_negative_balances": no_negative_balances,
        "negative_balance_counts": neg_balances,
        "balance_inconsistencies": inconsistencies,
    }


def validate_business_rules(df: pd.DataFrame, tolerance: float = 1e-2) -> dict[str, Any]:
    """Evaluate all 8 Phase 3 business rule conditions without altering data."""
    amount_report = validate_transaction_amounts(df)
    type_report = validate_transaction_types(df)
    fraud_report = validate_fraud_labels(df)
    balance_report = validate_balance_consistency(df, tolerance=tolerance)
    inconsistencies = balance_report["balance_inconsistencies"]

    is_fraud_col = fraud_report["columns"].get("isFraud", {})
    is_flagged_col = fraud_report["columns"].get("isFlaggedFraud", {})

    return {
        "negative_transaction_amounts": amount_report.get("negative_amount_count", -1),
        "negative_account_balances": balance_report["negative_balance_counts"],
        "zero_value_transactions": amount_report.get("zero_amount_count", -1),
        "unexpected_transaction_types": type_report.get("invalid_row_count", -1),
        "invalid_fraud_labels": is_fraud_col.get("invalid_value_count", -1),
        "invalid_flagged_fraud_labels": is_flagged_col.get("invalid_value_count", -1),
        "inconsistent_origin_balances": inconsistencies.get(
            "originator_balance_mismatch_count", -1
        ),
        "inconsistent_destination_balances_all": inconsistencies.get(
            "destination_balance_mismatch_all_count", -1
        ),
        "inconsistent_destination_balances_non_merchant": inconsistencies.get(
            "destination_balance_mismatch_non_merchant_count", -1
        ),
        "merchant_destination_accounts": inconsistencies.get(
            "merchant_destination_count", -1
        ),
    }


def generate_validation_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Run all PaySim validation checks and return a structured summary report."""
    schema_check = check_required_columns(df)
    missing_check = validate_missing_values(df)
    duplicate_check = validate_duplicates(df)
    dtype_check = validate_data_types(df)
    numerical_check = validate_numerical_columns(df)
    amount_check = validate_transaction_amounts(df)
    tx_type_check = validate_transaction_types(df)
    fraud_label_check = validate_fraud_labels(df)
    balance_check = check_balance_inconsistencies(df)
    business_rules = validate_business_rules(df)

    core_passed = all(
        [
            schema_check["passed"],
            missing_check["passed"],
            duplicate_check["passed"],
            dtype_check["passed"],
            numerical_check["passed"],
            amount_check["passed"],
            tx_type_check["passed"],
            fraud_label_check["passed"],
        ]
    )

    return {
        "overall_core_validation_passed": core_passed,
        "dataset_shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "required_columns": schema_check,
        "missing_values": missing_check,
        "duplicate_records": duplicate_check,
        "data_types": dtype_check,
        "numerical_columns": numerical_check,
        "transaction_amounts": amount_check,
        "transaction_types": tx_type_check,
        "fraud_labels": fraud_label_check,
        "balance_inconsistencies": balance_check,
        "business_rules": business_rules,
    }


def validate_final_dataset(
    df: pd.DataFrame,
    require_engineered_columns: bool = True,
) -> dict[str, Any]:
    """Validate the final processed dataset before saving or database loading."""
    expected_cols = list(REQUIRED_COLUMNS)
    if require_engineered_columns:
        expected_cols.extend(ENGINEERED_COLUMNS)

    schema_check = check_required_columns(df, required_columns=expected_cols)
    missing_check = validate_missing_values(df)
    duplicate_check = check_duplicate_records(df)
    dtype_check = validate_data_types(df)
    amount_check = validate_transaction_amounts(df)
    tx_type_check = validate_transaction_types(df)
    fraud_label_check = validate_fraud_labels(df)
    balance_check = validate_balance_consistency(df)

    passed = all(
        [
            schema_check["passed"],
            missing_check["passed"],
            duplicate_check["passed"],
            dtype_check["passed"],
            amount_check["passed"],
            tx_type_check["passed"],
            fraud_label_check["passed"],
            balance_check["passed_non_negative_balances"],
        ]
    )

    return {
        "passed": passed,
        "dataset_shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "required_columns": schema_check,
        "missing_values": missing_check,
        "duplicate_records": duplicate_check,
        "data_types": dtype_check,
        "transaction_amounts": amount_check,
        "transaction_types": tx_type_check,
        "fraud_labels": fraud_label_check,
        "balance_consistency": balance_check,
    }


def format_validation_report(summary: dict[str, Any]) -> str:
    """Format a validation summary dictionary into a human-readable text report."""
    shape = summary["dataset_shape"]
    lines = [
        "=== PAYSIM DATA VALIDATION SUMMARY ===",
        f"Rows: {shape['rows']:,} | Columns: {shape['columns']}",
        f"Overall Core Validation Passed: {summary['overall_core_validation_passed']}",
        "",
        f"1. Required Columns Passed: {summary['required_columns']['passed']} "
        f"(Missing: {summary['required_columns']['missing_columns']})",
        f"2. Missing Values Passed: {summary['missing_values']['passed']} "
        f"(Total Nulls: {summary['missing_values']['total_missing_values']:,})",
        f"3. Duplicate Records Passed: {summary['duplicate_records']['passed']} "
        f"(Duplicates: {summary['duplicate_records']['duplicate_count']:,})",
        f"4. Data Types Passed: {summary['data_types']['passed']}",
        f"5. Numerical Columns Passed: {summary['numerical_columns']['passed']}",
        f"6. Transaction Amounts Passed: {summary['transaction_amounts']['passed']}",
        f"7. Transaction Types Passed: {summary['transaction_types']['passed']} "
        f"(Invalid Rows: {summary['transaction_types']['invalid_row_count']:,})",
        f"8. Fraud Labels Passed: {summary['fraud_labels']['passed']}",
    ]

    bal = summary["balance_inconsistencies"]
    if bal.get("checked"):
        lines.extend(
            [
                "",
                "9. Balance Reconciliation Diagnostics (Informational):",
                f"   - Originator balance mismatches: {bal['originator_balance_mismatch_count']:,}",
                f"   - Destination mismatches (non-merchant): "
                f"{bal['destination_balance_mismatch_non_merchant_count']:,}",
                f"   - Merchant destination accounts ('M*'): {bal['merchant_destination_count']:,}",
            ]
        )

    return "\n".join(lines)
