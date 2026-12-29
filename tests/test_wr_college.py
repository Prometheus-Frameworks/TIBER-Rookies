"""Regression checks for the WR evidence edition. No network access required."""

import contextlib
import copy
import io
import json
import unittest

from scripts import build_wr_inputs as bt
from scripts import build_wr_college as wr


class CollegeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.payload = wr.build()
        cls.players = cls.payload["players"]
        cls.raw = {r["id"]: r for y in wr.CLASS_SIZES for r in wr.read(f"wr_{y}.json")}

    def test_scope(self):
        self.assertEqual(sum(p["draft_class"] >= 2026 for p in self.players.values()), 39)
        self.assertEqual(sum(len(p["history"]) for p in self.players.values()
                             if p["draft_class"] >= 2026), 145)
        for p in self.players.values():
            if p["draft_class"] < 2026:
                continue
            self.assertEqual(p["gaps"], [])
            self.assertEqual("postdraft" in p, p["draft_class"] == 2026)
            self.assertEqual(p["history"][-1]["team_games"], 12)
            self.assertIsNotNone(p["history"][-1]["active_share"])
            self.assertFalse({"grade", "score", "rank", "percentile", "adp"} & set(p))

    def test_historical_population(self):
        self.assertEqual(len(self.players), 138)
        for year, size, tested in [(2023, 33, 31), (2024, 35, 30), (2025, 31, 27)]:
            archive = [p for p in self.players.values() if p["draft_class"] == year]
            self.assertEqual(len(archive), size)
            self.assertEqual(sum(any(p["postdraft"]["drills"].values()) for p in archive), tested)
            for p in archive:
                self.assertEqual(p["history"][-1]["year"], year - 1)
                self.assertIsNotNone(p["history"][-1]["share"])
                self.assertIsNotNone(p["history"][-1]["ypta"])
                self.assertEqual(p["first25"]["status"] == "first", bool(p["age_at_milestone"]))
                self.assertEqual(p["gaps"], [])
                self.assertIsNotNone(p["history"][-1]["active_share"])
                self.assertIsNotNone(p["history"][-1]["active_ypta"])
                self.assertTrue(all(s["team_att"] and s["team_yards"] for s in p["history"]))
                raw = self.raw[p["id"]]
                self.assertTrue(not raw["note"] or raw["note"].startswith(p["name"]))
                self.assertEqual({k: v for k, v in p.items() if k != "postdraft"},
                                 wr.college(raw, year))
                self.assertFalse({"score", "rank", "adp", "outcome", "ppr_points"} & set(p))

    def test_historical_draft_and_testing(self):
        for key, team, pick in [("wr-tank-dell", "HOU", 69), ("wr-jalin-hyatt", "NYG", 73),
                                ("wr-arian-smith", "NYJ", 110), ("wr-konata-mumpfield", "LAR", 242),
                                ("wr-travis-hunter", "JAX", 2), ("wr-elijah-higgins", "MIA", 197)]:
            event = self.players[key]["postdraft"]
            self.assertEqual((event["team"], event["pick"]), (team, pick))
        self.assertEqual(self.players["wr-xavier-worthy"]["postdraft"]["drills"]["forty"], 4.21)
        self.assertIsNone(self.players["wr-malik-nabers"]["postdraft"]["drills"]["forty"])

    def test_no_season_vs_missing_data(self):
        player = copy.deepcopy(self.raw["jeremiah-smith"])
        player["first_year"] -= 1
        player.pop("age_at_milestone")
        self.assertEqual(wr.college(player, 2027)["first25"]["status"], "first_observed")
        player["cancelled"] = [dict(year=2023, school="Fixture", source="https://example.org/")]
        p = wr.college(player, 2027)
        self.assertEqual(p["gaps"], [])
        self.assertEqual(p["first25"]["college_year"], 2)
        player["cancelled"][0]["year"] = 2024
        with self.assertRaises(ValueError):
            wr.college(player, 2027)

    def test_negative_yards(self):
        row = self.raw["wr-cedric-tillman"]["history"][0]
        self.assertEqual(row["yards"], -3)
        self.assertLess(wr.season(row, 2018)["share"], 0)

    def test_regular_season_snapshot(self):
        # GP, catches, yards, TD, team yards and attempts as of November 28.
        expected = {
            "deuce-alexander": (12, 62, 854, 7, 3369, 444),
            "charlie-becker": (12, 64, 1246, 13, 2929, 309),
            "cam-coleman": (11, 28, 462, 8, 2736, 361),
            "ryan-colemanwilliams": (10, 38, 564, 5, 3009, 344),
            "collin-dixon": (12, 88, 1179, 14, 2801, 381),
            "kj-duff": (8, 45, 774, 9, 2381, 324),
            "jackson-harris": (12, 61, 925, 9, 3638, 460),
            "reed-harris": (12, 82, 1332, 13, 3075, 428),
            "carlos-hernandez": (12, 80, 1270, 8, 3621, 345),
            "nick-marsh": (12, 48, 846, 10, 2929, 309),
            "duce-robinson": (8, 24, 438, 4, 2728, 340),
            "junior-sherrill": (12, 76, 1089, 5, 2655, 381),
            "jeremiah-smith": (12, 94, 1572, 20, 3595, 395),
            "bryant-wesco-jr": (12, 52, 573, 1, 2167, 371),
            "ryan-wingo": (12, 59, 696, 4, 2736, 361),
            "wyatt-young": (12, 63, 964, 9, 4036, 452),
        }
        self.assertEqual(len(expected), 16)
        for key, raw in expected.items():
            s = self.players[key]["history"][-1]
            self.assertEqual(tuple(s[k] for k in ("games", "rec", "yards", "td",
                                                  "team_yards", "team_att")), raw)
            self.assertAlmostEqual(s["share"], raw[2] / raw[4])
            self.assertAlmostEqual(s["ypta"], raw[2] / raw[5])

    def test_earliest_year_and_transfer(self):
        smith = self.players["jeremiah-smith"]
        harris = self.players["reed-harris"]
        self.assertEqual(smith["first25"]["year"], 2024)
        self.assertEqual(smith["first25"]["seasons"], 3)
        self.assertEqual(smith["age_at_milestone"]["age"], 18)
        self.assertEqual(harris["first25"]["college_year"], 4)
        self.assertEqual(harris["first20"]["year"], 2024)
        self.assertEqual(harris["history"][0]["school"], "Boston College")
        self.assertEqual(harris["history"][-1]["school"], "Arizona State")

    def test_unrounded_boundary(self):
        self.assertEqual(self.players["nick-marsh"]["first25"]["year"], 2026)
        s = {"year": 2024, "team_yards": 4000, "college_year": 1}
        self.assertEqual(wr.milestone([dict(s, yards=999)], [], 25)["status"], "below")
        self.assertEqual(wr.milestone([dict(s, yards=1000)], [], 25)["year"], 2024)

    def test_appearances(self):
        s = self.players["kj-duff"]["history"][-1]
        self.assertEqual(s["games"], 8)
        self.assertAlmostEqual(s["share"], 774 / 2381)
        self.assertAlmostEqual(s["active_share"], 774 / 1818)
        dixon = self.players["collin-dixon"]["history"][0]
        self.assertEqual(dixon["share"], 0)
        self.assertIsNone(dixon["active_share"])
        self.assertEqual(self.players["charlie-becker"]["history"][0]["games"], 11)

    def test_coverage_gap_does_not_create_a_breakout(self):
        row = copy.deepcopy(self.raw["jeremiah-smith"])
        row.pop("age_at_milestone")
        row["history"].pop(0)
        p = wr.college(row, 2027)
        self.assertEqual(p["gaps"], [2024])
        self.assertEqual(p["first25"]["status"], "first_observed")
        self.assertEqual(p["first25"]["college_year"], 2)
        self.assertEqual(wr.milestone([], [2024], 25)["status"], "incomplete")

    def test_missing_dependencies(self):
        row = self.raw["wr-caleb-douglas"]["history"][-1]
        self.assertIsNone(wr.ratio(0, 0))
        missing = None
        p = wr.season(dict(row, team_att=missing, active_team_att=None), 2022)
        self.assertIsNone(p["ypta"])
        self.assertAlmostEqual(p["share"], 823 / 3547)
        p = wr.season(dict(row, team_yards=missing, active_team_yards=None), 2022)
        self.assertIsNone(p["share"])
        self.assertAlmostEqual(p["ypta"], 823 / 421)

    def test_evidence_is_additive(self):
        key = "wr-caleb-douglas"
        p = self.players[key].copy()
        post = p.pop("postdraft")
        self.assertEqual(p, wr.college(self.raw[key], 2026))
        self.assertEqual(p["first25"]["status"], "below")
        self.assertEqual(p["first20"]["year"], 2024)
        self.assertEqual((post["pick"], post["round"], post["team"]), (75, 3, "MIA"))
        self.assertEqual(post["drills"]["forty"], 4.39)
        self.assertEqual(self.players["wr-jakobi-lane"]["postdraft"]["drills"]["broad"], 129)
        self.assertTrue(all(v is None for v in self.players["wr-makai-lemon"]["postdraft"]["drills"].values()))
        self.assertEqual(sum(any(p.get("postdraft", {}).get("drills", {}).values())
                             for p in self.players.values() if p["draft_class"] == 2026), 19)

    def test_no_fake_age(self):
        raw = self.raw["jeremiah-smith"].copy()
        age = raw.pop("age_at_milestone")
        result = wr.college(raw, 2027)
        self.assertIsNone(result["age_at_milestone"])
        self.assertEqual(result["history"], self.players["jeremiah-smith"]["history"])
        with self.assertRaises(ValueError):
            wr.college(dict(raw, age_at_milestone=dict(age, year=2025)), 2027)

    def test_malformed_evidence(self):
        raw = self.raw["reed-harris"]
        with self.assertRaises(ValueError):
            wr.college(dict(raw, history=raw["history"] * 2), 2027)
        for patch in (dict(games=13), dict(active_team_yards=9000), dict(player_url=""),
                      dict(team_att=-1), dict(team_att=0), dict(active_team_yards=0), dict(games=0)):
            with self.assertRaises(ValueError):
                wr.season(dict(raw["history"][-1], **patch), 2023)
        event = wr.read("wr_2026_postdraft.json")[0]
        key = event["id"]
        for patch in (dict(school="Unknown"), dict(pick=None), dict(drills={}),
                      dict(drills=dict(event["drills"], forty=0))):
            with self.assertRaises(ValueError):
                wr.attach_postdraft({key: wr.college(self.raw[key], 2026)},
                                    [dict(event, **patch)], 2026)

    def test_division_changes(self):
        self.assertEqual(self.players["wr-ted-hurst"]["first25"]["college_year"], 3)
        s = self.players["wr-elijah-sarratt"]
        self.assertEqual(s["history"][0]["division"], "FCS")
        self.assertEqual(s["first20"]["year"], 2022)
        self.assertEqual(s["first25"]["year"], 2023)

    def test_reproducible(self):
        self.assertEqual(json.dumps(wr.build(), sort_keys=True), json.dumps(self.payload, sort_keys=True))

    def test_historical_inputs_only(self):
        rows = {row["id"]: row for row in bt.inputs(self.players)}
        self.assertEqual(len(rows), 99)
        self.assertFalse({"jeremiah-smith", "wr-caleb-douglas"} & rows.keys())
        self.assertTrue(all(not row["missing_years"] for row in rows.values()))
        self.assertTrue(all(row["draft_class"] in wr.ARCHIVE_PICKS for row in rows.values()))
        self.assertEqual(rows["wr-jalen-royals"]["first_25"], 3)
        self.assertEqual(self.players["wr-jalen-royals"]["history"][0]["active_team_yards"], 1632)
        self.assertEqual(self.players["wr-tank-dell"]["history"][1]["team_att"], 212)
        puka = rows["wr-puka-nacua"]
        self.assertEqual((puka["status_25"], puka["first_20"]), ("below", 3))
        self.assertIsNone(puka["first_25"])
        self.assertIsNone(puka["age_at_25"])
        self.assertIsNone(puka["forty"])

    def test_input_snapshot(self):
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            bt.main()
        self.assertEqual(stream.getvalue().encode("utf-8"), (bt.D / "wr_inputs.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
