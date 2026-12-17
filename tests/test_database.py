"""Database configuration, ETL unit tests, and conditional MySQL integration tests."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_loader import (
    EXPECTED_PROCESSED_COLUMNS,
    build_account_batch,
    classify_account_entity,
    load_cleaned_csv_to_mysql,
    reconcile_csv_and_mysql,
    validate_cleaned_columns,
)
from src.database_connection import (
    close_connection,
    get_mysql_connection,
    load_db_config,
    test_connection as check_db_connection,
)

ENV_PATH = PROJECT_ROOT / ".env"
CLEANED_CSV_PATH = PROJECT_ROOT / "data" / "processed" / "cleaned_transactions.csv"


def _live_mysql_ready() -> bool:
    if not ENV_PATH.is_file():
        return False
    try:
        cfg = load_db_config(env_file=ENV_PATH)
        status = check_db_connection(cfg)
        return bool(status.get("connected"))
    except Exception:
        return False


class TestDatabaseOfflineUnit(unittest.TestCase):
    """Offline unit tests for SQL scripts, env config, and ETL transformations."""

    def test_sql_scripts_exist_and_avoid_insert_ignore(self) -> None:
        sql_dir = PROJECT_ROOT / "sql"
        for filename in (
            "01_database_creation.sql",
            "02_table_creation.sql",
            "03_data_quality_checks.sql",
        ):
            path = sql_dir / filename
            self.assertTrue(path.is_file(), f"Missing SQL file: {filename}")
            content = path.read_text(encoding="utf-8")
            self.assertNotIn("INSERT IGNORE", content.upper())

        ddl = (sql_dir / "02_table_creation.sql").read_text(encoding="utf-8")
        for table_name in (
            "accounts",
            "transactions",
            "transaction_analytics",
            "etl_load_log",
        ):
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table_name}", ddl)

    def test_load_db_config_requires_credentials(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ValueError):
                load_db_config(env_file=None)

    def test_load_db_config_reads_environment(self) -> None:
        fake_env = {
            "MYSQL_HOST": "127.0.0.1",
            "MYSQL_PORT": "3306",
            "MYSQL_USER": "analyst",
            "MYSQL_PASSWORD": "placeholder_test_value",
            "MYSQL_DATABASE": "financial_fraud_db",
        }
        with patch.dict(os.environ, fake_env, clear=True):
            cfg = load_db_config(env_file=None)
            self.assertEqual(cfg.host, "127.0.0.1")
            self.assertEqual(cfg.port, 3306)
            self.assertEqual(cfg.user, "analyst")
            self.assertEqual(cfg.database, "financial_fraud_db")

    def test_test_connection_handles_missing_driver_or_server_cleanly(self) -> None:
        with patch(
            "src.database_connection.load_db_config",
            side_effect=ValueError("MySQL credentials are not configured."),
        ):
            result = check_db_connection()
            self.assertFalse(result["connected"])
            self.assertIsNotNone(result["error"])

    def test_validate_cleaned_columns(self) -> None:
        valid_df = pd.DataFrame(columns=EXPECTED_PROCESSED_COLUMNS)
        validate_cleaned_columns(valid_df)

        broken_df = valid_df.drop(columns=["transaction_category"])
        with self.assertRaises(ValueError):
            validate_cleaned_columns(broken_df)

    def test_build_account_batch_differentiates_roles_and_entities(self) -> None:
        chunk = pd.DataFrame(
            {
                "step": [1, 3, 5],
                "nameOrig": ["C_ORIG_ONLY", "C_BOTH", "C_ORIG_ONLY"],
                "nameDest": ["M_MERCH", "C_DEST_ONLY", "C_BOTH"],
            }
        )
        accounts = build_account_batch(chunk).set_index("account_identifier")

        self.assertEqual(accounts.loc["C_ORIG_ONLY", "account_role"], "ORIGIN")
        self.assertEqual(accounts.loc["C_ORIG_ONLY", "account_entity_type"], "CUSTOMER")
        self.assertEqual(accounts.loc["C_ORIG_ONLY", "first_seen_step"], 1)
        self.assertEqual(accounts.loc["C_ORIG_ONLY", "last_seen_step"], 5)

        self.assertEqual(accounts.loc["C_DEST_ONLY", "account_role"], "DESTINATION")
        self.assertEqual(accounts.loc["M_MERCH", "account_role"], "DESTINATION")
        self.assertEqual(accounts.loc["M_MERCH", "account_entity_type"], "MERCHANT")
        self.assertEqual(accounts.loc["C_BOTH", "account_role"], "BOTH")
        self.assertEqual(classify_account_entity("X_OTHER"), "OTHER")

    def test_load_cleaned_csv_to_mysql_commits_batches_and_rolls_back_on_error(self) -> None:
        sample_row = {col: 1 for col in EXPECTED_PROCESSED_COLUMNS}
        sample_row.update(
            {
                "type": "TRANSFER",
                "amount": 100.0,
                "nameOrig": "C1",
                "nameDest": "C2",
                "isFraud": 0,
                "isFlaggedFraud": 0,
                "transaction_category": "Peer-to-Peer Transfer",
                "fraud_status": "Non-Fraud",
            }
        )
        df = pd.DataFrame([sample_row, sample_row])

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = Path(tmpdir) / "cleaned_transactions.csv"
            df.to_csv(csv_path, index=False)

            mock_cursor = MagicMock()
            mock_conn = MagicMock()
            mock_conn.cursor.return_value = mock_cursor

            with patch("src.data_loader.get_mysql_connection", return_value=mock_conn):
                res = load_cleaned_csv_to_mysql(csv_path=csv_path, batch_size=1)
                self.assertEqual(res["batches_processed"], 2)
                self.assertEqual(res["rows_processed"], 2)
                self.assertGreaterEqual(mock_conn.commit.call_count, 2)

            # Verify rollback + audit log when executemany fails
            failing_cursor = MagicMock()
            failing_cursor.executemany.side_effect = RuntimeError("Simulated DB error")
            log_cursor = MagicMock()
            failing_conn = MagicMock()
            failing_conn.cursor.side_effect = [failing_cursor, log_cursor]

            with patch("src.data_loader.get_mysql_connection", return_value=failing_conn):
                with self.assertRaises(RuntimeError):
                    load_cleaned_csv_to_mysql(csv_path=csv_path, batch_size=2)
                failing_conn.rollback.assert_called_once()


@unittest.skipUnless(
    _live_mysql_ready(),
    "Live MySQL instance and configured .env not available locally.",
)
class TestDatabaseIntegration(unittest.TestCase):
    """Live MySQL integration tests executed only when MySQL & .env are active."""

    def test_tables_exist_and_integrity_checks_pass(self) -> None:
        cfg = load_db_config(env_file=ENV_PATH)
        conn = get_mysql_connection(cfg, include_database=True)
        try:
            cursor = conn.cursor()
            cursor.execute("SHOW TABLES")
            tables = {row[0] for row in cursor.fetchall()}
            self.assertTrue(
                {"accounts", "transactions", "transaction_analytics", "etl_load_log"}.issubset(
                    tables
                )
            )

            # PK uniqueness & fraud label checks
            cursor.execute(
                """
                SELECT
                    COUNT(*),
                    COUNT(DISTINCT transaction_id),
                    SUM(CASE WHEN isFraud NOT IN (0, 1) THEN 1 ELSE 0 END)
                FROM transactions
                """
            )
            total_rows, distinct_ids, invalid_fraud = cursor.fetchone()
            self.assertEqual(total_rows, distinct_ids)
            self.assertEqual(invalid_fraud or 0, 0)

            # Foreign key orphan check
            cursor.execute(
                """
                SELECT COUNT(*)
                FROM transactions t
                LEFT JOIN accounts a ON t.nameOrig = a.account_identifier
                WHERE a.account_identifier IS NULL
                """
            )
            self.assertEqual(cursor.fetchone()[0], 0)
            cursor.close()
        finally:
            close_connection(conn)

    @unittest.skipUnless(
        CLEANED_CSV_PATH.is_file(),
        "cleaned_transactions.csv not present for CSV-vs-MySQL reconciliation.",
    )
    def test_csv_mysql_reconciliation(self) -> None:
        cfg = load_db_config(env_file=ENV_PATH)
        report = reconcile_csv_and_mysql(CLEANED_CSV_PATH, config=cfg)
        self.assertTrue(report["reconciled"])


if __name__ == "__main__":
    unittest.main()
