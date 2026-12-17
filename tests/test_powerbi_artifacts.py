"""Unit tests verifying Phase 7 Power BI supporting files, theme JSON, and SQL views."""

from __future__ import annotations

import json
from pathlib import Path
import unittest

PROJECT_ROOT = Path(__file__).resolve().parent.parent


class TestPowerBIArtifacts(unittest.TestCase):
    """Verify Phase 7 Power BI configuration, documentation, and SQL view artifacts."""

    def test_required_powerbi_files_exist(self) -> None:
        required_paths = [
            PROJECT_ROOT / "powerbi" / "README.md",
            PROJECT_ROOT / "powerbi" / "dax_measures.md",
            PROJECT_ROOT / "powerbi" / "power_query_steps.md",
            PROJECT_ROOT / "powerbi" / "dashboard_design.md",
            PROJECT_ROOT / "powerbi" / "dashboard_validation.md",
            PROJECT_ROOT / "powerbi" / "theme.json",
            PROJECT_ROOT / "docs" / "powerbi_data_model.md",
            PROJECT_ROOT / "sql" / "10_powerbi_data_source.sql",
            PROJECT_ROOT / "screenshots" / "powerbi",
        ]
        for path in required_paths:
            self.assertTrue(path.exists(), f"Missing Phase 7 artifact: {path}")

    def test_theme_json_is_valid_with_exact_palette(self) -> None:
        theme_path = PROJECT_ROOT / "powerbi" / "theme.json"
        theme = json.loads(theme_path.read_text(encoding="utf-8"))
        self.assertEqual(theme["background"], "#101827")
        self.assertEqual(theme["foreground"], "#FFFFFF")
        self.assertEqual(theme["bad"], "#EF4444")
        self.assertEqual(theme["good"], "#14B8A6")
        self.assertEqual(theme["neutral"], "#AAB6C5")
        self.assertEqual(theme["tableAccent"], "#3B82F6")
        card_bg = theme["visualStyles"]["*"]["*"]["background"][0]["color"]["solid"]["color"]
        self.assertEqual(card_bg, "#1B2638")

    def test_powerbi_sql_views_defined(self) -> None:
        sql_text = (PROJECT_ROOT / "sql" / "10_powerbi_data_source.sql").read_text(
            encoding="utf-8"
        )
        for view_name in (
            "vw_pbi_transactions_fact",
            "vw_pbi_accounts_dim",
            "vw_pbi_simulation_time_dim",
            "vw_pbi_kpi_reconciliation",
        ):
            self.assertIn(f"CREATE OR REPLACE VIEW {view_name}", sql_text)
        self.assertNotIn("INSERT IGNORE", sql_text.upper())


if __name__ == "__main__":
    unittest.main()
