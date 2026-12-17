"""Reusable MySQL analytical execution and CSV export module.

Connects via environment-configured credentials in `src.database_connection`,
verifies database readiness before running analytics, supports parameterized
queries, handles SQL exceptions transparently, and exports verified query
results to `reports/sql_results/`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import pandas as pd

from src.database_connection import (
    DatabaseConfig,
    close_connection,
    get_mysql_connection,
)

REQUIRED_TABLES: tuple[str, ...] = (
    "accounts",
    "transactions",
    "transaction_analytics",
)

APPROVED_ANALYTICAL_QUERIES: dict[str, str] = {
    "fraud_summary": """
        SELECT
            COUNT(*) AS total_transactions,
            ROUND(SUM(amount), 2) AS total_transaction_value,
            SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) AS total_fraud_transactions,
            SUM(CASE WHEN isFraud = 0 THEN 1 ELSE 0 END) AS total_non_fraud_transactions,
            ROUND(SUM(CASE WHEN isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
            ROUND(SUM(CASE WHEN isFraud = 1 THEN amount ELSE 0 END), 2) AS total_fraud_exposure,
            SUM(CASE WHEN isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS flagged_transactions,
            SUM(CASE WHEN isFlaggedFraud = 1 AND isFraud = 1 THEN 1 ELSE 0 END) AS flagged_and_fraud_count
        FROM transactions
    """,
    "transaction_type_analysis": """
        SELECT
            t.type,
            ta.transaction_category,
            COUNT(*) AS transaction_count,
            ROUND(SUM(t.amount), 2) AS total_amount,
            ROUND(AVG(t.amount), 2) AS average_amount,
            SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS fraud_count,
            ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS fraud_rate_pct,
            ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS fraud_amount
        FROM transactions t
        INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
        GROUP BY t.type, ta.transaction_category
        ORDER BY transaction_count DESC
    """,
    "daily_transaction_trends": """
        SELECT
            ta.transaction_day,
            COUNT(*) AS daily_transactions,
            ROUND(SUM(t.amount), 2) AS daily_amount,
            SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS daily_fraud_count,
            ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS daily_fraud_exposure,
            ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS daily_fraud_rate_pct
        FROM transactions t
        INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
        GROUP BY ta.transaction_day
        ORDER BY ta.transaction_day ASC
    """,
    "account_activity": """
        WITH dest_top AS (
            SELECT nameDest AS account_identifier
            FROM transactions
            GROUP BY nameDest
            ORDER BY COUNT(*) DESC, SUM(amount) DESC
            LIMIT 250
        ),
        orig_top AS (
            SELECT nameOrig AS account_identifier
            FROM transactions
            GROUP BY nameOrig
            ORDER BY COUNT(*) DESC, SUM(amount) DESC
            LIMIT 250
        ),
        candidate_accounts AS (
            SELECT account_identifier FROM dest_top
            UNION
            SELECT account_identifier FROM orig_top
            UNION
            SELECT account_identifier FROM accounts WHERE account_role = 'BOTH'
        ),
        orig_stats AS (
            SELECT t.nameOrig AS account_identifier, COUNT(*) AS cnt, SUM(t.amount) AS val, SUM(t.isFraud) AS fraud_cnt
            FROM transactions t
            INNER JOIN candidate_accounts c ON t.nameOrig = c.account_identifier
            GROUP BY t.nameOrig
        ),
        dest_stats AS (
            SELECT t.nameDest AS account_identifier, COUNT(*) AS cnt, SUM(t.amount) AS val, SUM(t.isFraud) AS fraud_cnt
            FROM transactions t
            INNER JOIN candidate_accounts c ON t.nameDest = c.account_identifier
            GROUP BY t.nameDest
        )
        SELECT
            a.account_identifier,
            a.account_role,
            a.account_entity_type,
            COALESCE(o.cnt, 0) + COALESCE(d.cnt, 0) AS activity_count,
            ROUND(COALESCE(o.val, 0) + COALESCE(d.val, 0), 2) AS total_activity_value,
            COALESCE(o.fraud_cnt, 0) + COALESCE(d.fraud_cnt, 0) AS fraud_related_events
        FROM candidate_accounts c
        INNER JOIN accounts a ON c.account_identifier = a.account_identifier
        LEFT JOIN orig_stats o ON c.account_identifier = o.account_identifier
        LEFT JOIN dest_stats d ON c.account_identifier = d.account_identifier
        ORDER BY activity_count DESC, total_activity_value DESC
        LIMIT 100
    """,
    "high_value_transactions": """
        SELECT
            t.transaction_id,
            t.step,
            t.type,
            t.amount,
            t.nameOrig,
            t.nameDest,
            t.isFraud,
            t.isFlaggedFraud,
            ta.transaction_day,
            ta.origin_balance_error
        FROM transactions t
        INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
        WHERE ta.is_high_value_transaction = 1
        ORDER BY t.amount DESC
        LIMIT 500
    """,
    "fraud_kpi_summary": """
        SELECT
            COUNT(*) AS kpi_01_total_transactions,
            ROUND(SUM(t.amount), 2) AS kpi_02_total_transaction_amount,
            SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS kpi_03_total_fraud_transactions,
            ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS kpi_04_fraud_rate_pct,
            ROUND(SUM(CASE WHEN t.isFraud = 1 THEN t.amount ELSE 0 END), 2) AS kpi_05_total_fraud_amount,
            ROUND(AVG(t.amount), 2) AS kpi_06_avg_transaction_amount,
            ROUND(AVG(CASE WHEN t.isFraud = 1 THEN t.amount END), 2) AS kpi_07_avg_fraud_amount,
            ROUND(AVG(CASE WHEN t.isFraud = 0 THEN t.amount END), 2) AS kpi_08_avg_non_fraud_amount,
            SUM(CASE WHEN ta.is_high_value_transaction = 1 THEN 1 ELSE 0 END) AS kpi_09_high_value_count,
            SUM(CASE WHEN t.isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS kpi_10_flagged_count,
            SUM(
                CASE
                    WHEN ta.is_high_value_transaction = 1
                      OR (t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0 AND t.type IN ('TRANSFER', 'CASH_OUT'))
                      OR t.isFlaggedFraud = 1
                    THEN 1 ELSE 0
                END
            ) AS kpi_15_suspicious_transaction_count
        FROM transactions t
        INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
    """,
    "fraud_investigation_results": """
        SELECT 'High-Value TRANSFER' AS indicator_name,
               COUNT(*) AS matching_transactions,
               SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) AS actual_fraud_matches,
               ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4) AS precision_pct
        FROM transactions t
        INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
        WHERE t.type = 'TRANSFER' AND ta.is_high_value_transaction = 1
        UNION ALL
        SELECT 'High-Value CASH_OUT',
               COUNT(*),
               SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END),
               ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4)
        FROM transactions t
        INNER JOIN transaction_analytics ta ON t.transaction_id = ta.transaction_id
        WHERE t.type = 'CASH_OUT' AND ta.is_high_value_transaction = 1
        UNION ALL
        SELECT 'Empties Origin Balance (old > 0 & new = 0)',
               COUNT(*),
               SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END),
               ROUND(SUM(CASE WHEN t.isFraud = 1 THEN 1 ELSE 0 END) * 100.0 / NULLIF(COUNT(*), 0), 4)
        FROM transactions t
        WHERE t.oldbalanceOrg > 0 AND t.newbalanceOrig = 0
    """,
}


def verify_database_ready(config: DatabaseConfig | None = None) -> dict[str, Any]:
    """Verify MySQL connectivity, required tables, and non-empty reconciled rows."""
    conn = get_mysql_connection(config=config, include_database=True)
    try:
        cursor = conn.cursor()
        cursor.execute("SHOW TABLES")
        tables = {row[0] for row in cursor.fetchall()}
        missing_tables = [t for t in REQUIRED_TABLES if t not in tables]
        if missing_tables:
            raise RuntimeError(
                f"Database verification failed: missing tables {missing_tables}."
            )

        cursor.execute(
            """
            SELECT
                (SELECT COUNT(*) FROM transactions),
                (SELECT COUNT(*) FROM transaction_analytics),
                (SELECT COUNT(*) FROM accounts)
            """
        )
        tx_cnt, ta_cnt, acc_cnt = cursor.fetchone()
        cursor.close()

        if tx_cnt == 0 or tx_cnt != ta_cnt:
            raise RuntimeError(
                f"Database integrity verification failed: transactions={tx_cnt}, "
                f"transaction_analytics={ta_cnt}, accounts={acc_cnt}."
            )

        return {
            "verified": True,
            "transactions_count": int(tx_cnt),
            "analytics_count": int(ta_cnt),
            "accounts_count": int(acc_cnt),
        }
    finally:
        close_connection(conn)


def execute_query(
    query: str,
    params: Sequence[Any] | dict[str, Any] | None = None,
    config: DatabaseConfig | None = None,
) -> pd.DataFrame:
    """Execute a SQL SELECT query safely and return a Pandas DataFrame."""
    conn = get_mysql_connection(config=config, include_database=True)
    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        if params is not None:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in (cursor.description or [])]
        return pd.DataFrame(rows, columns=columns)
    except Exception as exc:
        raise RuntimeError(f"SQL query execution failed: {exc}") from exc
    finally:
        if cursor is not None:
            cursor.close()
        close_connection(conn)


def get_transactions_above_amount(
    min_amount: float,
    limit: int = 100,
    config: DatabaseConfig | None = None,
) -> pd.DataFrame:
    """Parameterized query retrieving transactions >= min_amount."""
    query = """
        SELECT transaction_id, step, type, amount, nameOrig, nameDest, isFraud, isFlaggedFraud
        FROM transactions
        WHERE amount >= %s
        ORDER BY amount DESC
        LIMIT %s
    """
    return execute_query(query, params=(float(min_amount), int(limit)), config=config)


def get_account_transactions(
    account_identifier: str,
    limit: int = 100,
    config: DatabaseConfig | None = None,
) -> pd.DataFrame:
    """Parameterized query retrieving activity for a synthetic account ID."""
    query = """
        SELECT transaction_id, step, type, amount, nameOrig, nameDest, isFraud, isFlaggedFraud
        FROM transactions
        WHERE nameOrig = %s OR nameDest = %s
        ORDER BY step ASC, transaction_id ASC
        LIMIT %s
    """
    return execute_query(
        query,
        params=(account_identifier, account_identifier, int(limit)),
        config=config,
    )


def export_query_to_csv(
    query: str,
    output_path: str | Path,
    params: Sequence[Any] | dict[str, Any] | None = None,
    config: DatabaseConfig | None = None,
) -> Path:
    """Execute a verified SQL query and save its DataFrame output to CSV."""
    df = execute_query(query=query, params=params, config=config)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def run_all_analytical_exports(
    output_dir: str | Path = Path("reports/sql_results"),
    config: DatabaseConfig | None = None,
) -> dict[str, Path]:
    """Verify database readiness, run all approved queries, and export CSVs."""
    verify_database_ready(config=config)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    exported: dict[str, Path] = {}
    for name, sql in APPROVED_ANALYTICAL_QUERIES.items():
        exported[name] = export_query_to_csv(
            query=sql,
            output_path=out_dir / f"{name}.csv",
            config=config,
        )
    return exported
