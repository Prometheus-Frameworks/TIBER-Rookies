"""Offline tests of the staging boundary. No CFBD requests."""
import json
import os
import subprocess
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from scripts import cfbd_cache
from scripts import stage_2027_discovery as stage


def row(key, day):
    return {"player_id": key, "cfbd_player_id": "cfbd-" + key, "last_seen_date": day,
            "operator_notes": "keep", "observed_production": {
                "season": 2026, "through_date": day, "pass_attempts": 2,
                "rush_attempts": 1, "receiving_yards": 20}}


class StageTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.enterContext(patch.object(stage, "ROOT", self.root))
        self.enterContext(patch.dict(os.environ, CFBD_API_KEY="sample", CFBD_CACHE_DIR="unused"))
        self.fetch = self.enterContext(patch.object(subprocess, "run", side_effect=self.fake_run))
        self.baseline = self.root / "data" / "raw" / stage.POOL
        self.baseline.parent.mkdir(parents=True)
        old = (stage.clock().date() - timedelta(days=1)).isoformat()
        self.seed = json.dumps({"class_year": 2027, "discovery_season": 2026, "status": "producer_only",
                                "last_run": {"run_date": old, "fbs_teams_requested": 1},
                                "players": [row("a", old), row("b", old)]})
        self.baseline.write_text(self.seed, encoding="utf-8")
        self.problem = ""

    def fake_run(self, command, *, cwd, env, check, **kwargs):
        self.assertTrue(check)
        self.assertEqual(command[1:3], ["-m", "scripts.discover_shadow_pool"])
        self.assertNotIn("sample", command)
        cache = Path(env["CFBD_CACHE_DIR"])
        self.assertTrue(cache.is_relative_to(self.root / ".cfbd_cache"))
        self.assertFalse(cache.exists())
        candidate = Path(command[command.index("--output") + 1])
        self.assertNotEqual(candidate, self.baseline)
        self.assertEqual(candidate.read_text(), self.seed)
        day = command[command.index("--run-date") + 1]
        with patch.dict(os.environ, env):
            for year in (2024, 2025, 2026):
                cfbd_cache.store(f"{stage.CFBD_BASE_URL}/teams/fbs?year={year}", [{"school": "U"}])
                cfbd_cache.store(stage.roster_url("U", year), [{"id": 1}])
            for cat in ("passing", "rushing", "receiving"):
                url = f"{stage.CFBD_BASE_URL}/stats/player/season?year=2026&category={cat}"
                cfbd_cache.store(url, [] if self.problem == "empty" else [{"season": 2026, "category": cat}])
            if self.problem == "stale":
                p = cfbd_cache.cache_path(url)
                p.write_text(json.dumps({**json.loads(p.read_text()), "fetched_at": "2000-01-01T00:00:00Z"}))
        data = json.loads(self.seed)
        data["last_run"].update(run_date=day, added=1, refreshed=1, rosters_empty_or_failed=[])
        data["players"][0] = row("a", day)
        data["players"].append(row("c", day))
        if self.problem == "roster":
            data["last_run"]["rosters_empty_or_failed"] = ["U"]
        if self.problem in ("player_id", "cfbd_player_id"):
            data["players"][2][self.problem] = data["players"][0][self.problem]
        if self.problem == "dropped":
            data["players"].pop(1)
        if self.problem == "stale_row":
            data["players"][2]["observed_production"]["through_date"] = "2000-01-01"
        candidate.write_text(json.dumps(data))

    def tearDown(self):
        self.assertEqual(self.baseline.read_text(), self.seed)
        self.assertEqual(list((self.root / ".cfbd_cache").glob("*")), [])

    def test_stages_separately_and_reports_retained(self):
        output = stage.stage()
        self.assertEqual(output.parent, self.root / "runs")
        self.assertEqual({p.name for p in output.iterdir()}, {"summary.json", stage.POOL})
        summary = json.loads((output / "summary.json").read_text())
        self.assertEqual(summary["retained_player_ids"], ["b"])
        self.assertEqual([summary[k] for k in ("added", "refreshed", "retained", "total")], [1, 1, 1, 3])
        staged = json.loads((output / stage.POOL).read_text())
        self.assertEqual(staged["players"][1], json.loads(self.seed)["players"][1])

    def test_missing_key(self):
        del os.environ["CFBD_API_KEY"]
        with self.assertRaisesRegex(ValueError, "CFBD_API_KEY"):
            stage.stage()
        self.fetch.assert_not_called()

    def test_no_candidate_on_bad_input(self):
        for issue in ("roster", "player_id", "cfbd_player_id", "dropped", "stale_row", "stale", "empty"):
            with self.subTest(issue=issue), self.assertRaises(ValueError):
                self.problem = issue
                stage.stage()
        self.assertFalse((self.root / "runs").exists())

    def test_producer_failure(self):
        self.fetch.side_effect = subprocess.CalledProcessError(1, ["mock"])
        with self.assertRaises(subprocess.CalledProcessError):
            stage.stage()
        self.assertFalse((self.root / "runs").exists())
