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
CLASS_SIZES = {2026: 23, 2027: 16}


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
    for field in ("year", "team_games", "games", "rec", "yards", "td"):
        require(type(s[field]) is int and s[field] >= 0, field)
    require(0 <= s["games"] <= s["team_games"] and s["team_games"] > 0, "games")
    require(s["td"] <= s["rec"] and (s["rec"] or not s["yards"]), "receiving line")
    require(s["games"] or not s["rec"], "no appearance with receptions")
    require(s["school"].strip() and s.get("division", "FBS") in ("FBS", "FCS", "DII"),
            "school or division")
    source(s["player_url"])
    source(s["team_url"])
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
    gaps = sorted(set(range(start, draft_class)) - {s["year"] for s in rows if s["team_yards"]})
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
    evidence = read("wr_2026_postdraft.json")
    require(len(evidence) == CLASS_SIZES[2026], "2026 draft coverage")
    attach_postdraft(players, evidence, 2026)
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
