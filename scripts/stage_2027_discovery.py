"""Stage a local candidate with python3 -m scripts.stage_2027_discovery.

Requires CFBD_API_KEY. Each run uses a new temporary cache and the tracked
pool as its additive baseline. Only the derived candidate and summary survive.
Fetch time establishes retrieval time, not the provider's last game included.
"""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from scripts.discover_shadow_pool import CFBD_BASE_URL, REFRESHABLE_FIELDS, roster_url

ROOT = Path(__file__).resolve().parents[1]
POOL = "2027_shadow_pool.json"


def clock():
    # cfbd_cache.store records timestamps to the second.
    return datetime.now(timezone.utc).replace(microsecond=0)


def index(pool):
    if (pool["class_year"], pool["discovery_season"], pool["status"]) != (2027, 2026, "producer_only"):
        raise ValueError("Unexpected discovery pool")
    rows = pool["players"]
    for field in ("player_id", "cfbd_player_id"):
        ids = {str(r[field] or "").strip() for r in rows}
        if not ids or "" in ids or len(ids) != len(rows):
            raise ValueError(f"Empty or duplicate {field}")
    return {r["player_id"]: r for r in rows}


def verify_fetch(cache, started, requested):
    """Require fresh, nonempty responses for all three seasons and stat categories."""
    finished = clock()
    responses = {}
    for path in cache.glob("*/*/*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        if not started <= datetime.fromisoformat(record["fetched_at"]) <= finished:
            raise ValueError("Stale CFBD response")
        payload = record["payload"]
        if not isinstance(payload, list) or not payload:
            raise ValueError("Empty CFBD response")
        responses[record["url"]] = payload
    for year in (2024, 2025, 2026):
        teams = {r["school"] for r in responses[f"{CFBD_BASE_URL}/teams/fbs?year={year}"]}
        if (year == 2026 and len(teams) != requested) or any(
            roster_url(team, year) not in responses for team in teams
        ):
            raise ValueError("Incomplete roster coverage")
    for category in ("passing", "rushing", "receiving"):
        rows = responses[f"{CFBD_BASE_URL}/stats/player/season?year=2026&category={category}"]
        if any(str(row["season"]) != "2026" or row["category"] != category for row in rows):
            raise ValueError("Stats season or category mismatch")


def summarize(before, after, day):
    old, new = index(before), index(after)
    run = after["last_run"]
    if run["run_date"] != day or run["rosters_empty_or_failed"] != [] or (
        run["fbs_teams_requested"] < before["last_run"]["fbs_teams_requested"]
    ):
        raise ValueError("Stale run or incomplete FBS coverage")
    retained = []
    for key, row in new.items():
        prior = old.get(key)
        if prior and any(row[k] != v for k, v in prior.items() if k not in REFRESHABLE_FIELDS):
            raise ValueError("Changed identity or operator history")
        obs = row["observed_production"]
        if row["last_seen_date"] != day or obs["through_date"] != day or obs["season"] != 2026:
            if prior != row:
                raise ValueError("Stale observation in a new or changed row")
            retained.append(key)
    added = len(new.keys() - old.keys())
    refreshed = len(old) - len(retained)
    if not old.keys() <= new.keys() or not refreshed or (added, refreshed) != (run["added"], run["refreshed"]):
        raise ValueError("Additive merge did not reconcile")
    for field in ("pass_attempts", "rush_attempts", "receiving_yards"):
        if not any(r["last_seen_date"] == day and r["observed_production"].get(field) is not None
                   for r in new.values()):
            raise ValueError(f"No fresh observations for {field}")
    return {"status": "candidate_only", "run_date": day, "previous_run": before["last_run"]["run_date"],
            "total": len(new), "added": added, "refreshed": refreshed, "retained": len(retained),
            "retained_player_ids": sorted(retained), "provider_game_cutoff": None}


def stage():
    if not os.environ.get("CFBD_API_KEY", "").strip().strip("'\"").strip():
        raise ValueError("CFBD_API_KEY is required in the local environment")
    baseline = ROOT / "data" / "raw" / POOL
    seed = baseline.read_bytes()
    before = json.loads(seed)
    index(before)
    started = clock()
    day = started.date().isoformat()
    if before["last_run"]["run_date"] >= day:
        raise ValueError("A newer UTC run date is required")
    cache_root = ROOT / ".cfbd_cache"
    cache_root.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=cache_root) as work:
        cache = Path(work) / "responses"
        candidate = Path(work) / POOL
        candidate.write_bytes(seed)
        subprocess.run(
            [sys.executable, "-m", "scripts.discover_shadow_pool", "--class-year", "2027",
             "--run-date", day, "--output", str(candidate)],
            cwd=ROOT, env={**os.environ, "CFBD_CACHE_DIR": str(cache)}, check=True,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        after = json.loads(candidate.read_bytes())
        summary = summarize(before, after, day)
        verify_fetch(cache, started, after["last_run"]["fbs_teams_requested"])
        if baseline.read_bytes() != seed:
            raise ValueError("Tracked baseline changed during retrieval")
        runs = ROOT / "runs"
        runs.mkdir(exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix=f"discovery-{day}-", dir=runs))
        (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        candidate.rename(output / POOL)
        return output


if __name__ == "__main__":
    try:
        print(stage())
    except subprocess.CalledProcessError as exc:
        sys.exit(f"CFBD discovery failed (exit {exc.returncode}). No candidate staged.")
    except (OSError, KeyError, TypeError, ValueError) as exc:
        sys.exit(f"No candidate staged. {exc}")
