"""The 2022-2025 promoted Rookie Alpha grades carry no Fantasy Points (SPORQ) input.

On 2026-12-15 the 2022-2025 classes were regraded on permitted inputs only (#317).
Twenty-two promoted grades had used SPORQ as or in their athletic score, and 23
prospect-context rows (the 22 plus Woody Marks, whose grade used RAS) carried a
SPORQ exceptional metric. These tests keep that input out and show the committed
exports reproduce from their bound inputs.
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEASONS = (2022, 2023, 2024, 2025)
ALPHA_DIR = ROOT / "exports/promoted/rookie-alpha"
RESTRICTED_ATHLETIC_SOURCES = {"SPORQ", "RAS_SPORQ_BLEND"}
PERMITTED_ATHLETIC_SOURCES = {"RAS", "RAS_PARTIAL", "NEUTRAL_DEFAULT", "COMBINE_FALLBACK", None}

REGRADED_IDS = {
    2022: ("rb-breece-hall",),
    2023: ("rb-bijan-robinson", "rb-jahmyr-gibbs"),
    2024: ("rb-trey-benson", "rb-marshawn-lloyd", "rb-blake-corum"),
    2025: (
        "rb-omarion-hampton", "rb-quinshon-judkins", "rb-trevon-henderson", "rb-kaleb-johnson",
        "rb-rj-harvey", "rb-bhayshul-tuten", "rb-trevor-etienne", "rb-jordan-james",
        "rb-jaydon-blue", "rb-dj-giddens", "rb-ollie-gordon-ii", "rb-devin-neal",
        "rb-tahj-brooks", "rb-damien-martinez", "rb-brashard-smith", "rb-kyle-monangai",
    ),
}
# No permitted athletic input exists for these two, so the producer's existing
# missing-input rule applies: a labelled neutral default at 0.50 confidence.
NEUTRAL_DEFAULT_IDS = {"rb-omarion-hampton", "rb-kaleb-johnson"}
WOODY_MARKS = "rb-woody-marks"
WOODY_MARKS_ALPHA = 58.4104


def load_export(season: int) -> dict:
    return json.loads((ALPHA_DIR / f"{season}_rookie_alpha_predraft_v0.json").read_text(encoding="utf-8"))


def load_context(season: int) -> list[dict]:
    return json.loads((ROOT / f"data/processed/{season}_prospect_context.json").read_text(encoding="utf-8"))


class RegradeRestrictedInputTests(unittest.TestCase):
    def test_there_are_22_regraded_grades(self):
        self.assertEqual(sum(len(ids) for ids in REGRADED_IDS.values()), 22)

    def test_no_restricted_text_in_promoted_files_or_context(self):
        for season in SEASONS:
            paths = [
                ALPHA_DIR / f"{season}_rookie_alpha_predraft_v0.json",
                ALPHA_DIR / f"{season}_rookie_alpha_predraft_v0.csv",
                ALPHA_DIR / f"{season}_manifest.json",
                ROOT / f"data/processed/{season}_prospect_context.json",
            ]
            for path in paths:
                with self.subTest(path=path.relative_to(ROOT).as_posix()):
                    self.assertNotIn("sporq", path.read_text(encoding="utf-8").lower())

    def test_no_restricted_athletic_source_in_any_row(self):
        for season in SEASONS:
            for row in load_export(season)["players"]:
                with self.subTest(season=season, player_id=row["player_id"]):
                    self.assertIn(row["scores"]["athletic_source"], PERMITTED_ATHLETIC_SOURCES)
            with (ALPHA_DIR / f"{season}_rookie_alpha_predraft_v0.csv").open(encoding="utf-8") as handle:
                for row in csv.DictReader(handle):
                    with self.subTest(season=season, csv_player_id=row["player_id"]):
                        self.assertNotIn(row.get("athletic_source"), RESTRICTED_ATHLETIC_SOURCES)

    def test_regraded_rows_use_permitted_athletic_inputs(self):
        for season, ids in REGRADED_IDS.items():
            rows = {row["player_id"]: row for row in load_export(season)["players"]}
            for pid in ids:
                with self.subTest(season=season, player_id=pid):
                    scores = rows[pid]["scores"]
                    if pid in NEUTRAL_DEFAULT_IDS:
                        self.assertEqual(scores["athletic_source"], "NEUTRAL_DEFAULT")
                        self.assertEqual(scores["athletic_score_0_100"], 50.0)
                        self.assertEqual(scores["athletic_confidence"], 0.5)
                    else:
                        self.assertIn(scores["athletic_source"], {"RAS", "RAS_PARTIAL"})
                        self.assertEqual(scores["athletic_score_0_100"], scores["ras_0_100"])

    def test_woody_marks_metadata_is_cleared_and_grade_unchanged(self):
        context = {row["player_id"]: row for row in load_context(2025)}
        export = {row["player_id"]: row for row in load_export(2025)["players"]}
        self.assertEqual(context[WOODY_MARKS]["exceptional_metrics"], [])
        self.assertFalse(export[WOODY_MARKS].get("exceptional_metrics"))
        self.assertEqual(export[WOODY_MARKS]["scores"]["athletic_source"], "RAS")
        self.assertEqual(export[WOODY_MARKS]["scores"]["rookie_alpha_0_100"], WOODY_MARKS_ALPHA)

    def test_manifests_bind_only_their_own_season_inputs(self):
        # Keeps unverified 2026 inputs (including the Love and Sadiq sources) and the
        # TE production profiles out of the regraded classes.
        for season in SEASONS:
            manifest = json.loads((ALPHA_DIR / f"{season}_manifest.json").read_text(encoding="utf-8"))
            for entry in manifest["input_files"]:
                with self.subTest(season=season, path=entry["path"]):
                    self.assertIn(f"/{season}_", entry["path"])
                    self.assertNotIn("te_production_profiles", entry["path"])

    def test_exports_reproduce_from_bound_inputs(self):
        for season in SEASONS:
            with self.subTest(season=season), tempfile.TemporaryDirectory() as directory:
                out = Path(directory)
                subprocess.run(
                    [sys.executable, "scripts/compute_rookie_alpha.py", "--season", str(season),
                     "--output-json", str(out / "export.json"),
                     "--output-csv", str(out / "export.csv"),
                     "--output-manifest", str(out / "manifest.json")],
                    cwd=ROOT, check=True, capture_output=True,
                )
                regenerated = json.loads((out / "export.json").read_text(encoding="utf-8"))
                committed = load_export(season)
                self.assertEqual(regenerated["players"], committed["players"])
                self.assertEqual(regenerated["coverage_summary"], committed["coverage_summary"])
                regenerated_manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
                committed_manifest = json.loads((ALPHA_DIR / f"{season}_manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(regenerated_manifest["input_files"], committed_manifest["input_files"])


if __name__ == "__main__":
    unittest.main()
