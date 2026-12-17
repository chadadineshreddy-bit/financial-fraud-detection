"""Modular data cleaning and feature engineering utilities for PaySim data.

All transformations preserve raw CSV immutability, keep original columns and
fraud labels intact, avoid automatic outlier removal, and record transparent
before-and-after cleaning metrics.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.data_validation import (
    BALANCE_COLUMNS,
    REQUIRED_COLUMNS,
    VALID_BINARY_LABELS,
    load_raw_dataset,
    validate_business_rules,
    validate_final_dataset,
)

TRANSACTION_CATEGORY_MAP: dict[str, str] = {
    "PAYMENT": "Merchant Payment",
    "TRANSFER": "Peer-to-Peer Transfer",
    "CASH_OUT": "Cash Withdrawal",
    "CASH_IN": "Cash Deposit",
    "DEBIT": "Account Debit",
}


def load_raw_data(
    file_path: str | Path = Path("data/raw/PS_20174392719_1491204439457_log.csv"),
    use_optimized_dtypes: bool = True,
    nrows: int | None = None,
) -> pd.DataFrame:
    """Load the raw PaySim dataset in read-only mode."""
    return load_raw_dataset(
        file_path=file_path,
        use_optimized_dtypes=use_optimized_dtypes,
        nrows=nrows,
    )


def analyze_missing_values(df: pd.DataFrame) -> pd.DataFrame:
    """Build a per-column missing-value audit table with documented strategies."""
    total_rows = len(df)
    records: list[dict[str, Any]] = []

    critical_cols = {
        "step",
        "type",
        "amount",
        "nameOrig",
        "nameDest",
        "isFraud",
        "isFlaggedFraud",
    }

    for col in df.columns:
        missing_count = int(df[col].isna().sum())
        missing_pct = (missing_count / total_rows * 100.0) if total_rows > 0 else 0.0

        if missing_count == 0:
            strategy = "No action required"
            reason = "Column has 0 missing values."
        elif col in critical_cols:
            strategy = "Drop incomplete rows"
            reason = (
                "Critical identifier, transaction type, amount, or label cannot be "
                "safely imputed without fabricating financial history."
            )
        elif col in BALANCE_COLUMNS:
            strategy = "Flag and retain (do not auto-impute zero)"
            reason = (
                "Missing balances may reflect untracked merchant/external accounts; "
                "replacing with zero could distort balance-error analytics."
            )
        else:
            strategy = "Inspect before imputation"
            reason = "Requires domain review prior to modifying."

        records.append(
            {
                "column": str(col),
                "missing_count": missing_count,
                "missing_percentage": round(missing_pct, 6),
                "recommended_strategy": strategy,
                "reason": reason,
            }
        )

    return pd.DataFrame(records)


def handle_missing_values(
    df: pd.DataFrame,
    drop_critical_nulls: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Handle missing values safely without blindly replacing nulls with zero.

    Only rows missing critical immutable fields (step, type, amount, nameOrig,
    nameDest, isFraud, isFlaggedFraud) are dropped when ``drop_critical_nulls``
    is True. Account balance columns are never blindly filled with zero.
    """
    cleaned = df.copy()
    original_rows = int(len(cleaned))
    audit_df = analyze_missing_values(cleaned)

    critical_cols = [
        col
        for col in (
            "step",
            "type",
            "amount",
            "nameOrig",
            "nameDest",
            "isFraud",
            "isFlaggedFraud",
        )
        if col in cleaned.columns
    ]

    rows_dropped = 0
    if drop_critical_nulls and critical_cols:
        before = len(cleaned)
        cleaned = cleaned.dropna(subset=critical_cols).reset_index(drop=True)
        rows_dropped = int(before - len(cleaned))

    summary = {
        "original_rows": original_rows,
        "rows_dropped_for_critical_nulls": rows_dropped,
        "final_rows": int(len(cleaned)),
        "total_missing_before": int(audit_df["missing_count"].sum()),
        "total_missing_after": int(cleaned.isna().sum().sum()),
        "audit_table": audit_df,
    }
    return cleaned, summary


def remove_confirmed_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Identify and remove only confirmed exact duplicate rows."""
    original_rows = int(len(df))
    exact_dup_count = int(df.duplicated(keep="first").sum())

    if exact_dup_count > 0:
        cleaned = df.drop_duplicates(keep="first").reset_index(drop=True)
    else:
        cleaned = df.copy()

    final_rows = int(len(cleaned))
    rows_removed = original_rows - final_rows

    summary = {
        "original_row_count": original_rows,
        "duplicate_count": exact_dup_count,
        "rows_removed": rows_removed,
        "final_row_count": final_rows,
    }
    return cleaned, summary


def clean_column_types(df: pd.DataFrame) -> pd.DataFrame:
    """Validate and standardize PaySim column data types without altering labels."""
    cleaned = df.copy()

    missing_required = [col for col in REQUIRED_COLUMNS if col not in cleaned.columns]
    if missing_required:
        raise ValueError(f"Missing required columns for type cleaning: {missing_required}")

    cleaned["step"] = pd.to_numeric(cleaned["step"], errors="raise").astype("int32")

    for float_col in (
        "amount",
        "oldbalanceOrg",
        "newbalanceOrig",
        "oldbalanceDest",
        "newbalanceDest",
    ):
        cleaned[float_col] = pd.to_numeric(cleaned[float_col], errors="raise").astype(
            "float64"
        )

    for label_col in ("isFraud", "isFlaggedFraud"):
        numeric_label = pd.to_numeric(cleaned[label_col], errors="raise")
        invalid_mask = ~numeric_label.isin(VALID_BINARY_LABELS)
        if invalid_mask.any():
            bad_vals = sorted(numeric_label[invalid_mask].unique().tolist())
            raise ValueError(
                f"Column '{label_col}' contains non-binary values: {bad_vals}. "
                "Fraud labels cannot be fabricated or coerced arbitrarily."
            )
        cleaned[label_col] = numeric_label.astype("int8")

    cleaned["type"] = (
        cleaned["type"].astype("string").str.strip().str.upper().astype("category")
    )
    cleaned["nameOrig"] = cleaned["nameOrig"].astype("string").str.strip()
    cleaned["nameDest"] = cleaned["nameDest"].astype("string").str.strip()

    return cleaned


def analyze_outliers(df: pd.DataFrame, column: str = "amount") -> dict[str, Any]:
    """Perform IQR and percentile outlier analysis without removing records."""
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not found for outlier analysis.")

    series = pd.to_numeric(df[column], errors="coerce").dropna()
    total_count = int(len(series))
    if total_count == 0:
        return {"column": column, "count": 0}

    q1 = float(series.quantile(0.25))
    q3 = float(series.quantile(0.75))
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    high_outlier_mask = df[column] > upper_fence
    low_outlier_mask = df[column] < lower_fence
    high_outlier_count = int(high_outlier_mask.sum())
    low_outlier_count = int(low_outlier_mask.sum())

    fraud_rate_high_outliers = None
    fraud_rate_non_outliers = None
    if "isFraud" in df.columns:
        if high_outlier_count > 0:
            fraud_rate_high_outliers = float(
                df.loc[high_outlier_mask, "isFraud"].mean() * 100.0
            )
        non_outlier_count = int((~high_outlier_mask).sum())
        if non_outlier_count > 0:
            fraud_rate_non_outliers = float(
                df.loc[~high_outlier_mask, "isFraud"].mean() * 100.0
            )

    percentiles = {
        "p01": float(series.quantile(0.01)),
        "p05": float(series.quantile(0.05)),
        "p25": q1,
        "p50": float(series.quantile(0.50)),
        "p75": q3,
        "p90": float(series.quantile(0.90)),
        "p95": float(series.quantile(0.95)),
        "p99": float(series.quantile(0.99)),
        "p99_9": float(series.quantile(0.999)),
        "max": float(series.max()),
    }

    return {
        "column": column,
        "count": total_count,
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_fence": lower_fence,
        "upper_fence": upper_fence,
        "high_outlier_count": high_outlier_count,
        "high_outlier_percentage": round(high_outlier_count / total_count * 100.0, 4),
        "low_outlier_count": low_outlier_count,
        "fraud_rate_in_high_outliers_pct": (
            round(fraud_rate_high_outliers, 4)
            if fraud_rate_high_outliers is not None
            else None
        ),
        "fraud_rate_in_non_outliers_pct": (
            round(fraud_rate_non_outliers, 4)
            if fraud_rate_non_outliers is not None
            else None
        ),
        "percentiles": percentiles,
        "outliers_removed": False,
        "decision_rationale": (
            "Outliers are retained because high-value transactions can represent "
            "either legitimate large transfers or high-exposure fraudulent events."
        ),
    }


def create_analytical_features(
    df: pd.DataFrame,
    high_value_quantile: float = 0.95,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Create documented analytical indicators while keeping original columns intact.

    Derived columns added:
      1. transaction_hour_proxy: (step - 1) % 24 (proxy hour within 24-step day)
      2. transaction_day: ((step - 1) // 24) + 1 (1-indexed simulation day)
      3. origin_balance_change: oldbalanceOrg - newbalanceOrig
      4. destination_balance_change: newbalanceDest - oldbalanceDest
      5. origin_balance_error: expected newbalanceOrig - actual newbalanceOrig
      6. destination_balance_error: expected newbalanceDest - actual newbalanceDest
      7. is_high_value_transaction: 1 if amount >= dataset quantile threshold else 0
      8. transaction_category: human-readable channel label
      9. fraud_status: 'Fraud' / 'Non-Fraud' mapped from isFraud
    """
    if not 0.0 < high_value_quantile < 1.0:
        raise ValueError("high_value_quantile must be strictly between 0 and 1.")

    featured = df.copy()
    tx_type = featured["type"].astype("string").str.strip().str.upper()
    is_cash_in = tx_type == "CASH_IN"

    # Time proxies derived from simulation step (1 step = 1 simulation hour)
    featured["transaction_hour_proxy"] = ((featured["step"] - 1) % 24).astype("int8")
    featured["transaction_day"] = (((featured["step"] - 1) // 24) + 1).astype("int16")

    # Balance movements
    featured["origin_balance_change"] = (
        featured["oldbalanceOrg"] - featured["newbalanceOrig"]
    )
    featured["destination_balance_change"] = (
        featured["newbalanceDest"] - featured["oldbalanceDest"]
    )

    # Expected post-transaction balances vs observed balances
    expected_orig = np.where(
        is_cash_in,
        featured["oldbalanceOrg"] + featured["amount"],
        featured["oldbalanceOrg"] - featured["amount"],
    )
    featured["origin_balance_error"] = expected_orig - featured["newbalanceOrig"]

    expected_dest = np.where(
        is_cash_in,
        featured["oldbalanceDest"] - featured["amount"],
        featured["oldbalanceDest"] + featured["amount"],
    )
    featured["destination_balance_error"] = expected_dest - featured["newbalanceDest"]

    # Distribution-based high-value transaction threshold (not arbitrary)
    high_value_threshold = float(featured["amount"].quantile(high_value_quantile))
    featured["is_high_value_transaction"] = (
        featured["amount"] >= high_value_threshold
    ).astype("int8")

    featured["transaction_category"] = (
        tx_type.map(TRANSACTION_CATEGORY_MAP).fillna("Other").astype("category")
    )
    featured["fraud_status"] = np.where(
        featured["isFraud"] == 1, "Fraud", "Non-Fraud"
    )

    metadata = {
        "high_value_quantile": high_value_quantile,
        "high_value_threshold_amount": high_value_threshold,
        "high_value_transaction_count": int(featured["is_high_value_transaction"].sum()),
        "engineered_columns": [
            "transaction_hour_proxy",
            "transaction_day",
            "origin_balance_change",
            "destination_balance_change",
            "origin_balance_error",
            "destination_balance_error",
            "is_high_value_transaction",
            "transaction_category",
            "fraud_status",
        ],
    }
    return featured, metadata


def generate_cleaning_summary(
    raw_df: pd.DataFrame,
    cleaned_df: pd.DataFrame,
    missing_summary: dict[str, Any],
    duplicate_summary: dict[str, Any],
    outlier_summary: dict[str, Any],
    feature_metadata: dict[str, Any],
    business_rules: dict[str, Any],
) -> pd.DataFrame:
    """Create a tabular summary comparing raw and cleaned dataset metrics."""
    raw_fraud = int((raw_df["isFraud"] == 1).sum()) if "isFraud" in raw_df.columns else 0
    clean_fraud = (
        int((cleaned_df["isFraud"] == 1).sum()) if "isFraud" in cleaned_df.columns else 0
    )

    rows = [
        ("original_row_count", int(len(raw_df))),
        ("cleaned_row_count", int(len(cleaned_df))),
        ("rows_removed_total", int(len(raw_df) - len(cleaned_df))),
        ("original_column_count", int(raw_df.shape[1])),
        ("cleaned_column_count", int(cleaned_df.shape[1])),
        ("missing_values_before", missing_summary["total_missing_before"]),
        ("missing_values_after", missing_summary["total_missing_after"]),
        ("exact_duplicates_detected", duplicate_summary["duplicate_count"]),
        ("exact_duplicates_removed", duplicate_summary["rows_removed"]),
        ("fraud_transactions_before", raw_fraud),
        ("fraud_transactions_after", clean_fraud),
        ("negative_amount_count", business_rules.get("negative_transaction_amounts", 0)),
        ("zero_amount_count", business_rules.get("zero_value_transactions", 0)),
        ("high_outliers_retained_iqr", outlier_summary.get("high_outlier_count", 0)),
        (
            "high_value_threshold_p95",
            round(feature_metadata.get("high_value_threshold_amount", 0.0), 4),
        ),
    ]
    return pd.DataFrame(rows, columns=["metric", "value"])


def save_processed_data(
    cleaned_df: pd.DataFrame,
    output_dir: str | Path = Path("data/processed"),
    quality_report_df: pd.DataFrame | None = None,
    cleaning_summary_df: pd.DataFrame | None = None,
) -> dict[str, Path]:
    """Save cleaned dataset and cleaning metadata reports to data/processed/.

    Explicitly prevents writing into any ``raw`` directory.
    """
    out_path = Path(output_dir)
    if "raw" in out_path.parts:
        raise ValueError("Refusing to write processed outputs into a 'raw' directory.")

    out_path.mkdir(parents=True, exist_ok=True)
    saved_paths: dict[str, Path] = {}

    cleaned_path = out_path / "cleaned_transactions.csv"
    cleaned_df.to_csv(cleaned_path, index=False)
    saved_paths["cleaned_transactions"] = cleaned_path

    if quality_report_df is not None:
        quality_path = out_path / "data_quality_report.csv"
        quality_report_df.to_csv(quality_path, index=False)
        saved_paths["data_quality_report"] = quality_path

    if cleaning_summary_df is not None:
        summary_path = out_path / "data_cleaning_summary.csv"
        cleaning_summary_df.to_csv(summary_path, index=False)
        saved_paths["data_cleaning_summary"] = summary_path

    return saved_paths


def run_cleaning_pipeline(
    raw_path: str | Path = Path("data/raw/PS_20174392719_1491204439457_log.csv"),
    output_dir: str | Path = Path("data/processed"),
    high_value_quantile: float = 0.95,
) -> dict[str, Any]:
    """Execute the full Phase 3 cleaning, validation, and feature pipeline."""
    raw_df = load_raw_data(raw_path)

    step1_df, missing_summary = handle_missing_values(raw_df)
    step2_df, duplicate_summary = remove_confirmed_duplicates(step1_df)
    typed_df = clean_column_types(step2_df)

    business_rules = validate_business_rules(typed_df)
    outlier_summary = analyze_outliers(typed_df, column="amount")
    featured_df, feature_metadata = create_analytical_features(
        typed_df, high_value_quantile=high_value_quantile
    )
    final_validation = validate_final_dataset(featured_df, require_engineered_columns=True)

    cleaning_summary_df = generate_cleaning_summary(
        raw_df=raw_df,
        cleaned_df=featured_df,
        missing_summary=missing_summary,
        duplicate_summary=duplicate_summary,
        outlier_summary=outlier_summary,
        feature_metadata=feature_metadata,
        business_rules=business_rules,
    )

    quality_rows = [
        {"check": k, "value": str(v)} for k, v in business_rules.items()
    ]
    quality_report_df = pd.DataFrame(quality_rows)

    saved_paths = save_processed_data(
        cleaned_df=featured_df,
        output_dir=output_dir,
        quality_report_df=quality_report_df,
        cleaning_summary_df=cleaning_summary_df,
    )

    return {
        "missing_summary": missing_summary,
        "duplicate_summary": duplicate_summary,
        "business_rules": business_rules,
        "outlier_summary": outlier_summary,
        "feature_metadata": feature_metadata,
        "final_validation": final_validation,
        "cleaning_summary_df": cleaning_summary_df,
        "quality_report_df": quality_report_df,
        "saved_paths": saved_paths,
    }
