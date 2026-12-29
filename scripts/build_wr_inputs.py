"""Freeze college, testing and draft inputs only. No NFL performance data.

Run from the repository root:
  python3 scripts/build_wr_inputs.py > wr_inputs.csv
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

if __package__:
    from . import build_wr_college as wr
else:
    import build_wr_college as wr


D = wr.DATA / "evaluation"
INPUTS = [wr.DATA / f"wr_{year}{suffix}.json" for year in wr.ARCHIVE_PICKS
          for suffix in ("", "_postdraft")]
ROOT = Path(__file__).resolve().parents[1]


def fingerprints():
    files = [Path(wr.__file__), Path(__file__).resolve(), ROOT / "docs/college/wr-college-v1.md", *INPUTS]
    return {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def verify_snapshot():
    expected = json.loads((D / "wr_inputs_snapshot.json").read_text(encoding="utf-8"))
    wr.require(fingerprints() == expected, "prospect input or documentation drift")


def inputs(players):
    group = [p for p in players.values() if p["draft_class"] in wr.ARCHIVE_PICKS]
    rows = []
    for p in sorted(group, key=lambda x: (x["draft_class"], x["postdraft"]["pick"])):
        year, pid, post = p["draft_class"], p["id"], p["postdraft"]
        last = p["history"][-1]
        result = dict(id=pid, name=p["name"], draft_class=year, school=last["school"],
                      role=post.get("role", "WR"), games=last["games"], team_games=last["team_games"],
                      rec=last["rec"], yards=last["yards"], td=last["td"],
                      team_yards=last["team_yards"], team_att=last["team_att"],
                      share=last["share"], ypta=last["ypta"], active_share=last["active_share"],
                      active_ypta=last["active_ypta"], peak_observed=p["peak_share"],
                      missing_years="|".join(map(str, p["gaps"])))
        for threshold in (25, 20):
            first = p[f"first{threshold}"]
            result[f"status_{threshold}"] = first["status"]
            result[f"first_{threshold}"] = first["college_year"] if first["status"] == "first" else None
        result["age_at_25"] = (p["age_at_milestone"] or {}).get("age")
        result.update(nfl_pick=post["pick"], nfl_round=post["round"], nfl_team=post["team"])
        result.update({k: post["drills"][k] for k in sorted(wr.DRILLS)})
        rows.append(result)
    return rows


def main():
    verify_snapshot()
    rows = inputs(wr.build()["players"])
    writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
