"""Unit tests for Phase 6 SQL analytics scripts and src/sql_analysis.py."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.sql_analysis import (
    APPROVED_ANALYTICAL_QUERIES,
    execute_query,
    get_transactions_above_amount,
    run_all_analytical_exports,
)


class TestSQLAnalysisModule(unittest.TestCase):
    """Offline tests verifying Phase 6 SQL scripts and Python query runner."""

    def test_phase6_sql_files_exist_and_reference_valid_schema(self) -> None:
        sql_dir = PROJECT_ROOT / "sql"
        expected_files = (
            "04_basic_analysis.sql",
            "05_advanced_analysis.sql",
            "06_business_insights.sql",
            "07_fraud_investigation.sql",
            "08_kpi_analysis.sql",
            "09_performance_analysis.sql",
        )
        for fname in expected_files:
            path = sql_dir / fname
            self.assertTrue(path.is_file(), f"Missing SQL script: {fname}")
            text = path.read_text(encoding="utf-8")
            self.assertIn("financial_fraud_db", text)
            self.assertIn("transactions", text)
            self.assertNotIn("INSERT IGNORE", text.upper())

    def test_approved_export_targets_present(self) -> None:
        expected_keys = {
            "fraud_summary",
            "transaction_type_analysis",
            "daily_transaction_trends",
            "account_activity",
            "high_value_transactions",
            "fraud_kpi_summary",
            "fraud_investigation_results",
        }
        self.assertEqual(set(APPROVED_ANALYTICAL_QUERIES.keys()), expected_keys)

    def test_parameterized_query_passes_params_to_cursor(self) -> None:
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {
                "transaction_id": 1,
                "step": 1,
                "type": "TRANSFER",
                "amount": 500000.0,
                "nameOrig": "C1",
                "nameDest": "C2",
                "isFraud": 1,
                "isFlaggedFraud": 0,
            }
        ]
        mock_cursor.description = [
            ("transaction_id",), ("step",), ("type",), ("amount",),
            ("nameOrig",), ("nameDest",), ("isFraud",), ("isFlaggedFraud",),
        ]
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        with patch("src.sql_analysis.get_mysql_connection", return_value=mock_conn):
            df = get_transactions_above_amount(min_amount=200000.0, limit=10)

        self.assertEqual(len(df), 1)
        mock_cursor.execute.assert_called_once()
        _, call_params = mock_cursor.execute.call_args[0]
        self.assertEqual(call_params, (200000.0, 10))
        mock_cursor.close.assert_called_once()

    def test_execute_query_raises_runtime_error_on_sql_failure(self) -> None:
        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("Syntax error in SQL")
        mock_conn = MagicMock()
        mock_conn.cursor.return_value = mock_cursor

        with patch("src.sql_analysis.get_mysql_connection", return_value=mock_conn):
            with self.assertRaises(RuntimeError):
                execute_query("SELECT * FROM non_existent_table")

    def test_run_all_analytical_exports_stops_when_db_unavailable(self) -> None:
        with patch(
            "src.sql_analysis.verify_database_ready",
            side_effect=RuntimeError("DB unavailable"),
        ):
            with self.assertRaises(RuntimeError):
                run_all_analytical_exports()


if __name__ == "__main__":
    unittest.main()
