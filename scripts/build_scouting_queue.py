"""Read the 2027 WR assignments and check them against a local discovery pool.

python3 -m scripts.build_scouting_queue [--pool PATH] [--show-leads]
Only the manual case list creates assignments. Standard output is for local review.
"""
import argparse
import csv
import json
from datetime import date
from pathlib import Path

from scripts.stage_2027_discovery import index

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "docs/2027-draft-board"
DEFAULT_POOL = ROOT / "data/raw/2027_shadow_pool.json"


def read_inputs():
    plan = json.loads((BOARD / "scouting-queue.json").read_text(encoding="utf-8"))
    edition = date.fromisoformat(plan["board_date"])
    with (BOARD / f"{edition}.csv").open(encoding="utf-8", newline="") as f:
        return plan, list(csv.DictReader(f))


def check_stage(case):
    stage = case["stage"]
    if stage not in ("film_ready", "in_review", "second_read", "closed"):
        raise ValueError("Unrecognized stage")
    if stage in ("second_read", "closed") and not (
        isinstance(case["review_evidence"], str) and case["review_evidence"].strip()
    ):
        raise ValueError("Review evidence required before second read")
    if stage == "closed":
        decision = case["decision"]
        if not isinstance(decision, dict) or not all(
            isinstance(decision.get(k), str) and decision[k].strip()
            for k in ("date", "reviewer", "action", "reason")
        ):
            raise ValueError("Closing requires an explicit, dated decision and reason")
        date.fromisoformat(decision["date"])
    elif case["decision"] is not None:
        raise ValueError("Keep decisions empty until operator review")


def build(pool, plan, board, show_leads=False):
    players = index(pool)
    run = pool["last_run"]
    day = date.fromisoformat(run["run_date"]).isoformat()
    if run["rosters_empty_or_failed"]:
        raise ValueError("Incomplete discovery coverage")
    rows = {row["pool_id"]: row for row in board}
    if not rows or len(rows) != len(board):
        raise ValueError("Empty or duplicate board identities")
    for key, row in rows.items():
        player = players.get(key)
        if not player or row["as_of"] != plan["board_date"] or (
            row["pool_cfbd_id"], row["player_name"], row["position"], row["college_at_cutoff"]
        ) != (
            str(player["cfbd_player_id"]), player["player_name"], player["position"], player["school"]
        ):
            raise ValueError(f"Recheck dated board identity for {key}")

    assigned = {}
    for case in plan["cases"]:
        key = case["pool_id"]
        if key in assigned or key not in rows:
            raise ValueError(f"Duplicate or unlisted assignment for {key}")
        row, player = rows[key], players[key]
        if row["position"] != "WR" or row["proposed_action"] not in ("open_profile", "conditional_profile"):
            raise ValueError(f"No profile assignment for {key} in this edition")
        check_stage(case)
        assigned[key] = {
            **case,
            "name": row["player_name"], "school": row["college_at_cutoff"],
            "seed_id": row["seed_id"] or None, "pool_cfbd_id": row["pool_cfbd_id"],
            "identity_review": row["identity_review"], "board_action": row["proposed_action"],
            "pool_last_seen": player["last_seen_date"],
            "seen_in_pool_run": player["last_seen_date"] == day,
        }

    current = []
    for p in players.values():
        seen = date.fromisoformat(p["last_seen_date"]).isoformat()
        if seen > day or p["observed_production"]["through_date"] != seen:
            raise ValueError(f"Inconsistent discovery date for {p['player_id']}")
        if seen == day:
            current.append(p)
    if not current:
        raise ValueError("No observations for pool run date")
    flags = [p for p in current if p["position"] == "WR" and p["breakout_flagged"] is True]
    leads = [p for p in flags if p["player_id"] not in rows]
    result = {
        "board_date": plan["board_date"], "review_date": plan["review_date"],
        "research": plan["research"], "pool_run": day,
        "pool_rows": len(players), "retained_from_prior_runs": len(players) - len(current),
        "observed_flagged_wr": len(flags), "off_board_wr_flags": len(leads),
        "cases": list(assigned.values()),
    }
    if show_leads:
        result["unassigned_leads"] = [
            {k: p[k] for k in ("player_id", "player_name", "school", "young_breakout")}
            for p in sorted(leads, key=lambda p: (p["player_name"], p["player_id"]))
        ]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pool", type=Path, default=DEFAULT_POOL)
    parser.add_argument("--show-leads", action="store_true")
    args = parser.parse_args()
    try:
        pool = json.loads(args.pool.read_text(encoding="utf-8"))
        print(json.dumps(build(pool, *read_inputs(), show_leads=args.show_leads), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
