import csv
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from scripts import read_rookie_packet as reader

DATE = "2026-12-22"
COMMIT = "74df1862edca42e25de80b9da04e4bbdad6ba593"
ISSUE = "https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211"
BOARD = f"https://github.com/Prometheus-Frameworks/TIBER-Rookies/blob/{COMMIT}/docs/2027-draft-board"
CASES = {
    "wr-reed-harris-arizona-state": (None, "5031157", "declaration_reported", "open_profile"),
    "wr-jeremiah-smith-ohio-state": (
        "wr-jeremiah-smith", "5079720", "decision_unverified", "conditional_profile",
    ),
    "wr-mario-craver-texas-a-m": ("wr-mario-craver", "5079345", "portal_intent_reported", "hold"),
    "wr-malachi-toney-miami": ("wr-malachi-toney", "5159175", "ordinary_2028_earliest", "devy_watch"),
}


class RookiePacketTests(unittest.TestCase):
    def test_packet_is_a_lossless_dated_row_with_sources(self):
        with (reader.BOARD_DIR / f"{DATE}.csv").open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertCountEqual([r["pool_id"] for r in rows], CASES.keys())
        for line, raw in enumerate(rows, 2):
            with self.subTest(player=raw["player_name"]):
                packet = reader.get_packet(boardDate=DATE, poolId=raw["pool_id"])
                self.assertEqual(json.loads(json.dumps(packet, allow_nan=False)), packet)
                self.assertEqual(packet["schemaVersion"], "tiber_rookie_packet_v0")
                self.assertEqual(packet["status"], "available")
                self.assertEqual(packet["row"], {k: v or None for k, v in raw.items()})
                snapshot = packet["snapshot"]
                self.assertEqual(snapshot["boardDate"], raw["as_of"])
                self.assertEqual(snapshot["commit"], COMMIT)
                self.assertEqual(snapshot["csvLine"], line)
                self.assertEqual(snapshot["reviewMode"], "manual")
                self.assertEqual(snapshot["reviewTarget"], "2026-12-25")
                sources = packet["sources"]
                self.assertEqual(sources["csv"], f"{BOARD}/{DATE}.csv#L{line}")
                self.assertEqual(sources["study"], f"{ISSUE}#issuecomment-7963519556")
                self.assertEqual(sources["receipt"], f"{ISSUE}#issuecomment-7964408676")
                for section in ("entry", "research"):
                    self.assertTrue(packet[section]["sources"])
                    for link in packet[section]["sources"]:
                        self.assertTrue(link["url"].startswith("https://"))

    def test_proposals_do_not_certify_identity_eligibility_or_grades(self):
        for key, expected in CASES.items():
            with self.subTest(pool_id=key):
                packet = reader.get_packet(DATE, key)
                row = packet["row"]
                self.assertEqual((row["seed_id"], row["pool_cfbd_id"], row["entry_evidence"],
                                  row["proposed_action"]), expected)
                self.assertEqual(row["identity_review"], "candidate_alias" if expected[0] else "pool_only")
                self.assertEqual(row["receiving_review"], "pending")
                for field in ("tiber_grade", "tiber_wr_rank", "consensus_wr_rank", "mock_pick_min",
                              "mock_pick_max", "mock_team", "actual_overall_pick", "actual_team"):
                    self.assertIsNone(row[field])
                for field in ("verifiedDeclaration", "nflApproval", "verifiedDraftEligibility"):
                    self.assertIsNone(packet["entry"][field])
                self.assertIsNone(packet["identity"]["verifiedSharedId"])
                self.assertIsNone(packet["identity"]["sleeperId"])
                self.assertIs(packet["identity"]["joinAllowed"], False)
        toney = reader.get_packet(DATE, "wr-malachi-toney-miami")
        self.assertEqual(toney["entry"]["ordinaryEarliestYear"], 2028)

    def test_production_is_limited_to_the_two_studied_receivers(self):
        expected = {"wr-reed-harris-arizona-state": (970, 97.0),
                    "wr-jeremiah-smith-ohio-state": (1149, 114.9)}
        for key in CASES:
            research = reader.get_packet(DATE, key)["research"]
            sample = research["production"]
            self.assertTrue(research["nextQuestion"])
            if key in expected:
                self.assertEqual(sample["remainingGames"], 10)
                self.assertEqual((sample["remainingYards"], sample["yardsPerGameRemaining"]), expected[key])
                self.assertTrue(research["filmCheck"])
            else:
                self.assertIsNone(sample)
                self.assertIsNone(research["filmCheck"])

    def test_rejects_dates_names_aliases_provider_ids_and_extra_arguments(self):
        with self.assertRaises(ValueError):
            reader.get_packet("2026-12-25", "wr-jeremiah-smith-ohio-state")
        for key in ("Jeremiah Smith", "wr-jeremiah-smith", "5079720", "../board", ""):
            with self.subTest(key=key), self.assertRaises(ValueError):
                reader.get_packet(DATE, key)
        with self.assertRaises(TypeError):
            reader.get_packet(DATE, "wr-jeremiah-smith-ohio-state", leagueId="1")

    def test_changed_files_fail_closed(self):
        for suffix in ("csv", "research.json"):
            with self.subTest(suffix=suffix), TemporaryDirectory() as folder:
                for name in (f"{DATE}.csv", f"{DATE}.research.json"):
                    (Path(folder) / name).write_bytes((reader.BOARD_DIR / name).read_bytes())
                (Path(folder) / f"{DATE}.{suffix}").write_text("changed", encoding="utf-8")
                with patch.object(reader, "BOARD_DIR", Path(folder)), self.assertRaises(ValueError):
                    reader.get_packet(DATE, "wr-jeremiah-smith-ohio-state")

    def test_duplicate_rows_are_ambiguous_even_with_a_matching_pin(self):
        csv_text = (reader.BOARD_DIR / f"{DATE}.csv").read_text(encoding="utf-8")
        notes = (reader.BOARD_DIR / f"{DATE}.research.json").read_text(encoding="utf-8")
        duplicate = csv_text + csv_text.splitlines()[1] + "\n"
        with patch.object(reader, "_read", side_effect=[duplicate, notes]):
            with self.assertRaisesRegex(ValueError, "Ambiguous"):
                reader.get_packet(DATE, "wr-reed-harris-arizona-state")
