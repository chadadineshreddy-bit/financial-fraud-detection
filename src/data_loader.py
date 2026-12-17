"""Reusable batch ETL loader and CSV-to-MySQL reconciliation utilities.

Reads `data/processed/cleaned_transactions.csv` in memory-safe batches, populates
`accounts`, `transactions`, and `transaction_analytics` using transactional
idempotent upserts (never `INSERT IGNORE`), logs batch outcomes, and reconciles
MySQL totals against the processed CSV.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.data_validation import ENGINEERED_COLUMNS, REQUIRED_COLUMNS
from src.database_connection import DatabaseConfig, close_connection, get_mysql_connection

EXPECTED_PROCESSED_COLUMNS: tuple[str, ...] = REQUIRED_COLUMNS + ENGINEERED_COLUMNS


def validate_cleaned_columns(df: pd.DataFrame) -> None:
    """Ensure all expected Phase 3 columns exist before database loading."""
    missing = [col for col in EXPECTED_PROCESSED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(
            f"Cleaned dataset is missing expected columns for MySQL loading: {missing}"
        )


def classify_account_entity(account_identifier: str) -> str:
    """Classify synthetic PaySim account prefix into CUSTOMER, MERCHANT, or OTHER."""
    if account_identifier.startswith("C"):
        return "CUSTOMER"
    if account_identifier.startswith("M"):
        return "MERCHANT"
    return "OTHER"


def build_account_batch(chunk_df: pd.DataFrame) -> pd.DataFrame:
    """Extract unique accounts from a chunk with differentiated roles and step bounds.

    Role assignment:
      - Appears only in nameOrig -> 'ORIGIN'
      - Appears only in nameDest -> 'DESTINATION'
      - Appears in both nameOrig and nameDest -> 'BOTH'
    """
    orig_df = (
        chunk_df.groupby("nameOrig", as_index=False, observed=False)["step"]
        .agg(first_seen_step="min", last_seen_step="max")
        .rename(columns={"nameOrig": "account_identifier"})
    )
    orig_df["is_origin"] = True
    orig_df["is_dest"] = False

    dest_df = (
        chunk_df.groupby("nameDest", as_index=False, observed=False)["step"]
        .agg(first_seen_step="min", last_seen_step="max")
        .rename(columns={"nameDest": "account_identifier"})
    )
    dest_df["is_origin"] = False
    dest_df["is_dest"] = True

    combined = pd.concat([orig_df, dest_df], ignore_index=True)
    combined["account_identifier"] = combined["account_identifier"].astype(str)

    aggregated = combined.groupby("account_identifier", as_index=False).agg(
        is_origin=("is_origin", "max"),
        is_dest=("is_dest", "max"),
        first_seen_step=("first_seen_step", "min"),
        last_seen_step=("last_seen_step", "max"),
    )

    aggregated["account_role"] = np.where(
        aggregated["is_origin"] & aggregated["is_dest"],
        "BOTH",
        np.where(aggregated["is_origin"], "ORIGIN", "DESTINATION"),
    )
    aggregated["account_entity_type"] = aggregated["account_identifier"].map(
        classify_account_entity
    )

    return aggregated[
        [
            "account_identifier",
            "account_role",
            "account_entity_type",
            "first_seen_step",
            "last_seen_step",
        ]
    ]


def _upsert_accounts_batch(cursor: Any, accounts_df: pd.DataFrame) -> None:
    sql = """
        INSERT INTO accounts (
            account_identifier,
            account_role,
            account_entity_type,
            first_seen_step,
            last_seen_step
        )
        VALUES (%s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            account_role = CASE
                WHEN accounts.account_role = VALUES(account_role) THEN accounts.account_role
                ELSE 'BOTH'
            END,
            first_seen_step = LEAST(accounts.first_seen_step, VALUES(first_seen_step)),
            last_seen_step = GREATEST(accounts.last_seen_step, VALUES(last_seen_step))
    """
    records = [
        (
            str(r.account_identifier),
            str(r.account_role),
            str(r.account_entity_type),
            int(r.first_seen_step),
            int(r.last_seen_step),
        )
        for r in accounts_df.itertuples(index=False)
    ]
    cursor.executemany(sql, records)


def _upsert_transactions_batch(cursor: Any, chunk_df: pd.DataFrame) -> None:
    sql = """
        INSERT INTO transactions (
            transaction_id, step, type, amount, nameOrig, oldbalanceOrg,
            newbalanceOrig, nameDest, oldbalanceDest, newbalanceDest,
            isFraud, isFlaggedFraud
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            step = VALUES(step),
            type = VALUES(type),
            amount = VALUES(amount),
            nameOrig = VALUES(nameOrig),
            oldbalanceOrg = VALUES(oldbalanceOrg),
            newbalanceOrig = VALUES(newbalanceOrig),
            nameDest = VALUES(nameDest),
            oldbalanceDest = VALUES(oldbalanceDest),
            newbalanceDest = VALUES(newbalanceDest),
            isFraud = VALUES(isFraud),
            isFlaggedFraud = VALUES(isFlaggedFraud)
    """
    records = [
        (
            int(r.transaction_id),
            int(r.step),
            str(r.type),
            round(float(r.amount), 2),
            str(r.nameOrig),
            round(float(r.oldbalanceOrg), 2),
            round(float(r.newbalanceOrig), 2),
            str(r.nameDest),
            round(float(r.oldbalanceDest), 2),
            round(float(r.newbalanceDest), 2),
            int(r.isFraud),
            int(r.isFlaggedFraud),
        )
        for r in chunk_df.itertuples(index=False)
    ]
    cursor.executemany(sql, records)


def _upsert_analytics_batch(cursor: Any, chunk_df: pd.DataFrame) -> None:
    sql = """
        INSERT INTO transaction_analytics (
            transaction_id, transaction_day, transaction_hour_proxy,
            origin_balance_change, destination_balance_change,
            origin_balance_error, destination_balance_error,
            is_high_value_transaction, transaction_category, fraud_status
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            transaction_day = VALUES(transaction_day),
            transaction_hour_proxy = VALUES(transaction_hour_proxy),
            origin_balance_change = VALUES(origin_balance_change),
            destination_balance_change = VALUES(destination_balance_change),
            origin_balance_error = VALUES(origin_balance_error),
            destination_balance_error = VALUES(destination_balance_error),
            is_high_value_transaction = VALUES(is_high_value_transaction),
            transaction_category = VALUES(transaction_category),
            fraud_status = VALUES(fraud_status)
    """
    records = [
        (
            int(r.transaction_id),
            int(r.transaction_day),
            int(r.transaction_hour_proxy),
            round(float(r.origin_balance_change), 2),
            round(float(r.destination_balance_change), 2),
            round(float(r.origin_balance_error), 2),
            round(float(r.destination_balance_error), 2),
            int(r.is_high_value_transaction),
            str(r.transaction_category),
            str(r.fraud_status),
        )
        for r in chunk_df.itertuples(index=False)
    ]
    cursor.executemany(sql, records)


def _log_etl_batch(
    conn: Any,
    source_file: str,
    batch_number: int,
    rows_processed: int,
    status: str,
    error_message: str | None = None,
) -> None:
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
            INSERT INTO etl_load_log (
                source_file, batch_number, rows_processed, status, error_message
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (source_file, batch_number, rows_processed, status, error_message),
        )
        conn.commit()
    finally:
        cursor.close()


def load_cleaned_csv_to_mysql(
    csv_path: str | Path = Path("data/processed/cleaned_transactions.csv"),
    config: DatabaseConfig | None = None,
    batch_size: int = 25_000,
) -> dict[str, Any]:
    """Load `cleaned_transactions.csv` into MySQL in idempotent transactional batches."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Processed dataset not found at '{path}'. "
            "Run Phase 3 (notebooks/02_data_cleaning.ipynb) before loading MySQL."
        )

    conn = get_mysql_connection(config=config, include_database=True)
    total_rows_loaded = 0
    batch_number = 0
    failed_batches: list[dict[str, Any]] = []

    try:
        row_offset = 1
        with pd.read_csv(path, chunksize=batch_size) as reader:
            for chunk_df in reader:
                batch_number += 1
                validate_cleaned_columns(chunk_df)

                chunk_with_id = chunk_df.copy()
                chunk_with_id["transaction_id"] = range(
                    row_offset, row_offset + len(chunk_with_id)
                )
                row_offset += len(chunk_with_id)

                accounts_batch = build_account_batch(chunk_with_id)
                cursor = conn.cursor()
                try:
                    conn.start_transaction()
                    _upsert_accounts_batch(cursor, accounts_batch)
                    _upsert_transactions_batch(cursor, chunk_with_id)
                    _upsert_analytics_batch(cursor, chunk_with_id)
                    conn.commit()

                    total_rows_loaded += len(chunk_with_id)
                    _log_etl_batch(
                        conn,
                        source_file=path.name,
                        batch_number=batch_number,
                        rows_processed=len(chunk_with_id),
                        status="SUCCESS",
                    )
                except Exception as exc:
                    conn.rollback()
                    failed_batches.append(
                        {"batch_number": batch_number, "error": str(exc)}
                    )
                    _log_etl_batch(
                        conn,
                        source_file=path.name,
                        batch_number=batch_number,
                        rows_processed=len(chunk_with_id),
                        status="FAILED",
                        error_message=str(exc),
                    )
                    raise RuntimeError(
                        f"ETL failed at batch {batch_number}: {exc}"
                    ) from exc
                finally:
                    cursor.close()
    finally:
        close_connection(conn)

    return {
        "source_file": str(path),
        "batches_processed": batch_number,
        "rows_processed": total_rows_loaded,
        "failed_batches": failed_batches,
    }


def reconcile_csv_and_mysql(
    csv_path: str | Path = Path("data/processed/cleaned_transactions.csv"),
    config: DatabaseConfig | None = None,
    chunksize: int = 100_000,
) -> dict[str, Any]:
    """Compare processed CSV totals against loaded MySQL tables."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"Processed CSV not found at '{path}'.")

    csv_rows = 0
    csv_fraud = 0
    csv_non_fraud = 0
    csv_total_amount = 0.0
    csv_type_counts: dict[str, int] = {}
    csv_nulls = 0

    for chunk in pd.read_csv(path, chunksize=chunksize):
        validate_cleaned_columns(chunk)
        csv_rows += len(chunk)
        csv_fraud += int((chunk["isFraud"] == 1).sum())
        csv_non_fraud += int((chunk["isFraud"] == 0).sum())
        csv_total_amount += float(chunk["amount"].sum())
        csv_nulls += int(chunk[list(REQUIRED_COLUMNS)].isna().sum().sum())
        for k, v in chunk["type"].value_counts().to_dict().items():
            csv_type_counts[str(k)] = csv_type_counts.get(str(k), 0) + int(v)

    conn = get_mysql_connection(config=config, include_database=True)
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            """
            SELECT
                COUNT(*) AS db_rows,
                COUNT(DISTINCT transaction_id) AS db_distinct_ids,
                SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS db_fraud,
                SUM(CASE WHEN isFraud = 0 THEN 1 ELSE 0 END) AS db_non_fraud,
                ROUND(SUM(amount), 2) AS db_total_amount
            FROM transactions
            """
        )
        db_summary = cursor.fetchone()

        cursor.execute(
            "SELECT type, COUNT(*) AS cnt FROM transactions GROUP BY type"
        )
        db_type_counts = {str(row["type"]): int(row["cnt"]) for row in cursor.fetchall()}
        cursor.close()
    finally:
        close_connection(conn)

    db_rows = int(db_summary["db_rows"] or 0)
    db_distinct = int(db_summary["db_distinct_ids"] or 0)
    db_fraud = int(db_summary["db_fraud"] or 0)
    db_non_fraud = int(db_summary["db_non_fraud"] or 0)
    db_amount = float(db_summary["db_total_amount"] or 0.0)

    reconciled = (
        csv_rows == db_rows == db_distinct
        and csv_fraud == db_fraud
        and csv_non_fraud == db_non_fraud
        and abs(round(csv_total_amount, 2) - round(db_amount, 2)) <= 0.05
        and csv_type_counts == db_type_counts
    )

    return {
        "reconciled": reconciled,
        "csv": {
            "row_count": csv_rows,
            "fraud_count": csv_fraud,
            "non_fraud_count": csv_non_fraud,
            "total_amount": round(csv_total_amount, 2),
            "type_distribution": csv_type_counts,
            "core_null_count": csv_nulls,
        },
        "mysql": {
            "row_count": db_rows,
            "distinct_transaction_id_count": db_distinct,
            "fraud_count": db_fraud,
            "non_fraud_count": db_non_fraud,
            "total_amount": round(db_amount, 2),
            "type_distribution": db_type_counts,
        },
    }
