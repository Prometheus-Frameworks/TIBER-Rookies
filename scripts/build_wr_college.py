"""Build a descriptive WR snapshot, independent of the promoted Rookie Alpha model.

Run from the repository root:
  python3 scripts/build_wr_college.py
  python3 scripts/build_wr_college.py --javascript
  python3 -m unittest discover -s tests -p test_wr_college.py
"""

import argparse
import json
import math
import re
from pathlib import Path
from urllib.parse import urlsplit

DATA = Path(__file__).resolve().parents[1] / "data" / "college"
DRILLS = {"forty", "vertical", "broad", "bench", "shuttle", "three_cone"}
EDITION = "2026-12-28"
FORMULA = "wr-college-v1"
ARCHIVE_PICKS = {
    2023: (20, 21, 22, 23, 39, 50, 55, 63, 69, 73, 74, 79, 94, 100, 125, 131,
           133, 150, 159, 177, 185, 187, 191, 195, 197, 205, 206, 210, 219, 228, 244, 253, 256),
    2024: (4, 6, 9, 23, 28, 31, 32, 33, 34, 37, 52, 65, 80, 84, 92, 100,
           102, 110, 113, 135, 142, 152, 156, 170, 182, 184, 185, 187, 191, 213, 216, 225, 235, 241, 253),
    2025: (2, 8, 19, 23, 34, 39, 55, 58, 69, 70, 74, 79, 87, 102, 103, 108,
           110, 128, 133, 136, 138, 158, 166, 203, 208, 235, 238, 240, 242, 244, 252),
}
CLASS_SIZES = {**{year: len(picks) for year, picks in ARCHIVE_PICKS.items()}, 2026: 23, 2027: 16}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source(url):
    parsed = urlsplit(url or "")
    require(parsed.scheme == "https" and parsed.hostname, "missing HTTPS evidence")


def ratio(yards, total):
    return round(yards / total, 8) if total else None


def season(row, start):
    """Missing denominators suppress only their dependent measures."""
    s = dict(row)
    for field in ("year", "team_games", "games", "rec", "td"):
        require(type(s[field]) is int and s[field] >= 0, field)
    # A completed pass can lose yards. Preserve negative season totals.
    require(type(s["yards"]) is int, "yards")
    require(0 <= s["games"] <= s["team_games"] and s["team_games"] > 0, "games")
    require(s["td"] <= s["rec"] and (s["rec"] or not s["yards"]), "receiving line")
    require(s["games"] or not s["rec"], "no appearance with receptions")
    require(s["school"].strip() and s.get("division", "FBS") in ("FBS", "FCS", "DII", "DIII", "JUCO"),
            "school or division")
    source(s["player_url"])
    source(s["team_url"])
    if "dnp_url" in s:
        source(s["dnp_url"])
    for url in s.get("postseason_urls", []):
        source(url)
    for key in ("team_yards", "team_att"):
        total = s.setdefault(key, None)
        played = s.get("active_" + key)
        for n in (total, played):
            require(n is None or (type(n) is int and n >= 0), key)
        if played is not None:
            require(s["games"] or played == 0, "DNP denominator")
            if total is not None:
                require(played <= total, "active denominator")
                require(s["games"] != s["team_games"] or played == total, "schedule mismatch")
        if total and s["games"] == s["team_games"]:
            played = total
            s["active_" + key] = total
        amount = s["yards" if key == "team_yards" else "rec"]
        require(total is None or amount <= total, "team totals")
        require(played is None or amount <= played, "appearance totals")
    # Compare integers before formatting. Never decide qualification from a rounded percent.
    s.update(college_year=s["year"] - start + 1,
             share=ratio(s["yards"], s["team_yards"]),
             ypta=ratio(s["yards"], s["team_att"]),
             active_share=ratio(s["yards"], s.get("active_team_yards")),
             active_ypta=ratio(s["yards"], s.get("active_team_att")))
    return s


def milestone(rows, gaps, threshold):
    hits = [s for s in rows if s["team_yards"]
            and s["yards"] * 100 >= threshold * s["team_yards"]]
    first = hits[0] if hits else {}
    uncertain = any(year < first.get("year", math.inf) for year in gaps)
    return dict(threshold=threshold, year=first.get("year"), college_year=first.get("college_year"),
                status=(("first_observed" if uncertain else "first") if hits
                        else ("incomplete" if uncertain else "below")),
                seasons=len(hits))


def college(player, draft_class):
    """No post-draft, market or previous model fields enter this calculation."""
    p = {k: player[k] for k in ("id", "name", "first_year", "bio_url", "note")}
    start = p["first_year"]
    require(type(start) is int and 1900 <= start < draft_class, "entry year")
    source(p["bio_url"])
    require(re.fullmatch(r"[a-z0-9-]+", p["id"]) and p["name"].strip(), "identity")
    rows = sorted((season(r, start) for r in player["history"]), key=lambda s: s["year"])
    years = [r["year"] for r in rows]
    require(len(set(years)) == len(rows), "duplicate season")
    require(years and years[0] >= start and years[-1] == draft_class - 1, "season range")
    # A verified cancellation advances the entry-year clock but cannot hide a breakout.
    cancelled = set()
    for item in player.get("cancelled", []):
        year = item["year"]
        require(type(year) is int and start <= year < draft_class and year not in years
                and year not in cancelled and item["school"].strip(), "cancelled season")
        source(item["source"])
        cancelled.add(year)
    if cancelled:
        p["cancelled"] = sorted(player["cancelled"], key=lambda item: item["year"])
    gaps = sorted(set(range(start, draft_class)) - cancelled
                  - {s["year"] for s in rows if s["team_yards"]})
    first = milestone(rows, gaps, 25)
    age = player.get("age_at_milestone")
    if age:
        age = dict(age, as_of=f'{age["year"]}-09-01')
        source(age["source"])
        require(first["status"] == "first" and age["year"] == first["year"]
                and type(age["age"]) is int and 14 <= age["age"] <= 60, "milestone age")
    measured = [r for r in rows if r["share"] is not None]
    peak = max(measured, key=lambda s: s["share"], default={})
    return dict(**p, draft_class=draft_class, history=rows, gaps=gaps, first25=first,
                first20=milestone(rows, gaps, 20), age_at_milestone=age,
                peak_year=peak.get("year"), peak_share=peak.get("share"))


def attach_postdraft(players, evidence, draft_class):
    # A separate join prevents draft results and incomplete drills from altering college history.
    picks = set()
    for event in evidence:
        p = players[event["id"]]
        require(p["draft_class"] == draft_class and p["name"] == event["name"]
                and p["history"][-1]["school"] == event["school"], "postdraft identity")
        require("postdraft" not in p and event["pick"] not in picks, "duplicate draft event")
        require(type(event["round"]) is int and 1 <= event["round"] <= 7
                and type(event["pick"]) is int and event["pick"] > 0
                and re.fullmatch("[A-Z]{2,3}", event["team"]), "actual draft selection")
        picks.add(event["pick"])
        source(event["draft_url"])
        source(event["testing_url"])
        if event.get("testing_check_url"):
            source(event["testing_check_url"])
        require(set(event["drills"]) == DRILLS, "drill schema")
        for k, v in event["drills"].items():
            if v is not None:
                require(type(v) in (int, float) and math.isfinite(v) and v > 0, k)
        p["postdraft"] = {k: v for k, v in event.items() if k not in ("id", "name", "school")}


def read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def build():
    players, team_seasons = {}, {}
    for year, count in CLASS_SIZES.items():
        cohort = read(f"wr_{year}.json")
        require(len(cohort) == count, f"{year} coverage")
        for row in cohort:
            p = college(row, year)
            require(p["id"] not in players, "duplicate receiver")
            players[p["id"]] = p
            for s in p["history"]:
                key = (s["year"], s["school"])
                totals = (s["team_games"], s["team_yards"], s["team_att"])
                require(team_seasons.setdefault(key, totals) == totals, "team season mismatch")
    for year in (*ARCHIVE_PICKS, 2026):
        evidence = read(f"wr_{year}_postdraft.json")
        require(len(evidence) == CLASS_SIZES[year], f"{year} draft coverage")
        if year in ARCHIVE_PICKS:
            require(tuple(sorted(e["pick"] for e in evidence)) == ARCHIVE_PICKS[year],
                    f"{year} pick set")
        attach_postdraft(players, evidence, year)
    return dict(version=FORMULA, as_of=EDITION, position="WR", window="regular_season",
                combine_schedule="https://www.nfl.com/_amp/2026-nfl-scouting-combine-dates-times-how-to-watch-and-more",
                players=players)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--javascript", action="store_true", help="emit a static browser data file")
    args = parser.parse_args()
    payload = json.dumps(build(), ensure_ascii=False, sort_keys=True, allow_nan=False,
                         separators=(",", ":"))
    print("const CollegeData=" + payload + ";" if args.javascript else payload)


if __name__ == "__main__":
    main()
