"""The 2026 Rookie Alpha inputs and exports carry no Fantasy Points-linked sources.

On 2026-12-15 the 2026 class was regraded with every Fantasy Points-linked source
removed (#317): Fantasy Points itself, Scott Barrett's charting and X posts that
cite either. That took out 37 prospect-context research enrichments, one combine
three-cone time, one big-board rank, the Brett Whitefield board from positional
consensus and the Kenyon Sadiq TE production profile. Stripped rows keep breakout
fields only where compute_breakout_age.py reproduces them, and the cached
age-adjusted production file is rebuilt from the cleaned context. These tests
keep them out.
The only allowed mentions are the removal notes that say why a value is gone.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESTRICTED = re.compile(
    r"sporq|fantasy ?points|fantasypoints|barrett|fpdata|ffdataroma|\bffx\b|x[ _]research|hudl|whitefield",
    re.IGNORECASE,
)
REMOVAL_NOTE = "Fantasy Points-linked"

INPUTS = (
    "data/processed/2026_prospect_context.json",
    "data/raw/2026_combine_results.json",
    "data/processed/2026_draft_capital_proxy.json",
    "data/processed/2026_positional_consensus.json",
)
EXPORTS = (
    "exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json",
    "exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.csv",
    "exports/promoted/rookie-alpha/2026_manifest.json",
    "exports/promoted/rookie-alpha/2026_rookie_alpha_postdraft_v0.json",
    "exports/promoted/rookie-alpha/2026_rookie_alpha_postdraft_v0.csv",
    "exports/promoted/rookie-alpha/2026_rookie_alpha_postdraft_team_context_v0.json",
    "exports/promoted/rookie-alpha/2026_rookie_alpha_postdraft_role_context_v0.json",
    "exports/promoted/rookie-transition-profile/2026_rookie_transition_profile_v0.json",
    "exports/promoted/rookie-transition-profile/2026_rookie_transition_profile_v0.csv",
    "exports/candidate/rookie-transition-profile/2026_rookie_transition_profile_v0.json",
    "exports/promoted/historical-comps/2026_historical_comps_v0.json",
)
# Fields a research-enriched context row may keep: the breakout-age computation only.
KEPT_CONTEXT_FIELDS = {
    "player_id", "player_name", "position", "school", "class_year", "early_declare_flag",
    "breakout_age", "age_at_first_impact_season", "young_breakout_flag", "dob", "dob_seeded",
    "breakout_strength", "breakout_confidence", "seasons_available", "breakout_age_rating_0_100",
    "breakout_label", "evidence_tags", "context_flags", "evidence_summary", "context_source",
}
STRIPPED_CONTEXT_ROWS = 38


def load(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class Regrade2026RestrictedSourceTests(unittest.TestCase):
    def test_no_restricted_marker_outside_removal_notes(self):
        for path in INPUTS + EXPORTS:
            for number, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
                if RESTRICTED.search(line) and REMOVAL_NOTE not in line:
                    self.fail(f"{path}:{number} names a restricted source")

    def test_stripped_context_rows_keep_only_breakout_fields(self):
        stripped = [row for row in load(INPUTS[0]) if REMOVAL_NOTE in (row.get("context_source") or "")]
        self.assertEqual(len(stripped), STRIPPED_CONTEXT_ROWS)
        for row in stripped:
            with self.subTest(player_id=row["player_id"]):
                self.assertLessEqual(set(row), KEPT_CONTEXT_FIELDS)
                self.assertIsNone(row["evidence_summary"])
                self.assertEqual(row["context_flags"], [])
                self.assertLessEqual(set(row["evidence_tags"]), {"young_breakout", "early_declare"})
                self.assertIsNone(row["breakout_age_rating_0_100"])
                self.assertIsNone(row["breakout_label"])

    def test_removed_single_values_stay_removed(self):
        combine = {row["player_id"]: row for row in load(INPUTS[1])}
        self.assertIsNone(combine["wr-denzel-boston"]["three_cone"])
        self.assertIsNone(combine["wr-denzel-boston"]["three_cone_source"])
        proxy = {row["player_id"]: row for row in load(INPUTS[2])}
        self.assertIsNone(proxy["wr-antonio-williams"]["big_board_rank"])

    def test_positional_consensus_drops_the_whitefield_board(self):
        names = [source["source"] for source in load(INPUTS[3])["sources"]]
        self.assertNotIn("brett_whitefield_big_board_2026", names)

    def test_combined_board_matches_the_cleaned_big_board_ranks(self):
        # combined_big_board_2026 is derived from the draft proxy's big_board_rank,
        # so a rank removed there must not survive here.
        proxy = {row["player_id"]: row for row in load(INPUTS[2])}
        board = next(s for s in load(INPUTS[3])["sources"] if s["source"] == "combined_big_board_2026")
        ids = {entry["player_id"] for entry in board["entries"]}
        self.assertNotIn("wr-antonio-williams", ids)
        for entry in board["entries"]:
            self.assertEqual(entry["overall_rank"], proxy[entry["player_id"]]["big_board_rank"], entry["player_id"])
        for position in {entry["position"] for entry in board["entries"]}:
            ranks = sorted(entry["overall_rank"] for entry in board["entries"] if entry["position"] == position)
            dense = {rank: i + 1 for i, rank in enumerate(sorted(set(ranks)))}
            for entry in board["entries"]:
                if entry["position"] == position:
                    self.assertEqual(entry["positional_rank"], dense[entry["overall_rank"]], entry["player_id"])

    def test_sadiq_te_production_profile_is_gone(self):
        self.assertFalse((ROOT / "data/processed/te_production_profiles/te-kenyon-sadiq_career.json").exists())

    def test_age_adjusted_production_reproduces_from_cleaned_context(self):
        # Rookie Alpha blends this cached file into production, so a stale copy
        # would carry removed context fields (such as the teammate flag) into grades.
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "age_adjusted.json"
            subprocess.run(
                [sys.executable, "scripts/compute_age_adjusted_production.py", "--output", str(out)],
                cwd=ROOT, check=True, capture_output=True,
            )
            committed = load("data/processed/2026_age_adjusted_production.json")
            self.assertEqual(json.loads(out.read_text(encoding="utf-8")), committed)

    def test_predraft_export_reproduces_from_bound_inputs(self):
        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory)
            subprocess.run(
                [sys.executable, "scripts/compute_rookie_alpha.py", "--season", "2026",
                 "--output-json", str(out / "export.json"),
                 "--output-csv", str(out / "export.csv"),
                 "--output-manifest", str(out / "manifest.json")],
                cwd=ROOT, check=True, capture_output=True,
            )
            regenerated = json.loads((out / "export.json").read_text(encoding="utf-8"))
            committed = load(EXPORTS[0])
            self.assertEqual(regenerated["players"], committed["players"])
            self.assertEqual(regenerated["coverage_summary"], committed["coverage_summary"])
            manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["input_files"], load(EXPORTS[2])["input_files"])


if __name__ == "__main__":
    unittest.main()
