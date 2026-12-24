import json
import unittest

from scripts.build_scouting_queue import BOARD, DEFAULT_POOL, build, read_inputs


class QueueTest(unittest.TestCase):
    def setUp(self):
        self.plan, self.board = read_inputs()
        self.pool = json.loads(DEFAULT_POOL.read_text(encoding="utf-8"))

    def queue(self):
        return build(self.pool, self.plan, self.board, show_leads=True)

    def test_first_assignments_are_distinct_from_flags(self):
        view = self.queue()
        self.assertEqual([p["name"] for p in view["cases"]], ["Jeremiah Smith", "Reed Harris"])
        smith, harris = view["cases"]
        self.assertEqual(smith["board_action"], "conditional_profile")
        self.assertEqual(smith["identity_review"], "candidate_alias")
        self.assertIsNone(harris["seed_id"])
        self.assertEqual(harris["identity_review"], "pool_only")
        self.assertEqual(view["pool_run"], self.pool["last_run"]["run_date"])
        board_ids = {p["pool_id"] for p in self.board}
        self.assertFalse(board_ids.intersection(p["player_id"] for p in view["unassigned_leads"]))
        self.assertNotIn("unassigned_leads", build(self.pool, self.plan, self.board))
        for case in view["cases"]:
            path, anchor = case["film"].split("#")
            self.assertIn("## " + anchor.replace("-", " ").title(), (BOARD / path).read_text())

    def test_retained_flags_do_not_count_as_fresh(self):
        lead = self.queue()["unassigned_leads"][0]
        row = next(p for p in self.pool["players"] if p["player_id"] == lead["player_id"])
        row["last_seen_date"] = "2026-01-01"
        with self.assertRaisesRegex(ValueError, "date"):
            self.queue()
        row["observed_production"]["through_date"] = row["last_seen_date"]
        self.assertNotIn(lead, self.queue()["unassigned_leads"])

    def test_evidence_does_not_become_a_grade_or_a_decision(self):
        case = self.plan["cases"][0]
        case.update(stage="second_read", review_evidence="synthetic test reference")
        record = self.queue()["cases"][0]
        self.assertEqual(record["stage"], "second_read")
        self.assertIsNone(record["decision"])
        self.assertNotIn("grade", record)
        self.assertNotIn("rank", record)
        case["decision"] = dict(date="2026-12-25", reviewer="test", action="hold", reason="test")
        with self.assertRaisesRegex(ValueError, "operator review"):
            self.queue()
        case["stage"] = "closed"
        self.assertEqual(self.queue()["cases"][0]["decision"]["action"], "hold")

    def test_no_name_only_fallback_or_silent_transfer(self):
        row = self.board[0]
        for k in ("pool_cfbd_id", "pool_id", "college_at_cutoff", "as_of"):
            with self.subTest(k=k), self.assertRaisesRegex(ValueError, "identity"):
                build(self.pool, self.plan, [{**row, k: "changed"}] + self.board[1:])

    def test_no_duplicate_or_held_assignments(self):
        for key in (self.plan["cases"][0]["pool_id"], self.board[2]["pool_id"], self.board[3]["pool_id"]):
            self.plan["cases"][1]["pool_id"] = key
            with self.assertRaises(ValueError):
                self.queue()

    def test_no_unsupported_closeout(self):
        case = self.plan["cases"][0]
        case.update(stage="closed", decision=None, review_evidence=None)
        with self.assertRaisesRegex(ValueError, "evidence"):
            self.queue()
        case["review_evidence"] = "test reference"
        with self.assertRaisesRegex(ValueError, "decision"):
            self.queue()

    def test_rejects_partial_inputs_and_ambiguous_identities(self):
        self.pool["last_run"]["rosters_empty_or_failed"] = ["missing"]
        with self.assertRaisesRegex(ValueError, "coverage"):
            self.queue()
        self.pool["last_run"]["rosters_empty_or_failed"] = []
        self.pool["players"].append(self.pool["players"][0])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.queue()
