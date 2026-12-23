"""Read one unranked WR packet from the December 22 working board (#322).

    from scripts.read_rookie_packet import get_packet
    packet = get_packet(boardDate="2026-12-22", poolId="wr-reed-harris-arizona-state")

The JSON-compatible result uses the tiber_rookie_packet_v0 contract. Its row
preserves CSV text (including IDs) and maps empty cells to None. Availability
means only that a local row exists. The dated research notes summarize the
linked Research #211 study. Neither input establishes a shared player ID.
"""

import csv
import hashlib
import io
import json
from pathlib import Path

BOARD_DIR = Path(__file__).resolve().parents[1] / "docs" / "2027-draft-board"
DATE = "2026-12-22"
COMMIT = "74df1862edca42e25de80b9da04e4bbdad6ba593"
REPO = "https://github.com/Prometheus-Frameworks/TIBER-Rookies"
BOARD = f"{REPO}/blob/{COMMIT}/docs/2027-draft-board"
RAW = f"{REPO}/blob/57908d14f42ba740270bd5e242813a9fbf7e0e85/data/raw"
RECEIPT = "https://github.com/Prometheus-Frameworks/TIBER-Research/issues/211#issuecomment-7964408676"

# Bind both inputs to this edition. Never silently repoint its source links.
CSV_SHA256 = "34808b67ccb01885af837e0dd1c1fdc27fec8ea38295f1bd95240bab316021de"
NOTES_SHA256 = "4a82bf30adbdc2614adf9dee1e073657f042b068da63c57797e14591e08cb1c7"


def _read(suffix: str, expected: str) -> str:
    # Normalize checkout line endings before comparing with the LF source.
    text = (BOARD_DIR / f"{DATE}.{suffix}").read_text(encoding="utf-8")
    if hashlib.sha256(text.encode("utf-8")).hexdigest() != expected:
        raise ValueError("Working board or research notes changed. Review the edition first.")
    return text


def _production(sample: dict | None) -> dict | None:
    if sample is None:
        return None
    games = sample["games"] - len(sample["removed"])
    yards = sample["yards"] - sum(game["yards"] for game in sample["removed"])
    return {
        **sample,
        "through": "2026-11-28",
        "window": "Regular season. Exclude the two highest receiving-yardage games.",
        "remainingGames": games,
        "remainingYards": yards,
        "yardsPerGameRemaining": yards / games,
    }


def get_packet(boardDate: str, poolId: str) -> dict:
    """Accept only the exact dated local key. Reject unknown or ambiguous rows."""
    if boardDate != DATE:
        raise ValueError("Unsupported board date")
    rows = list(csv.DictReader(io.StringIO(_read("csv", CSV_SHA256))))
    notes = json.loads(_read("research.json", NOTES_SHA256))
    ids = [row["pool_id"] for row in rows]
    if len(set(ids)) != len(rows) or set(ids) != set(notes):
        raise ValueError("Ambiguous or unmatched board rows")
    if poolId not in ids:
        raise ValueError("Unknown local pool ID")

    index = ids.index(poolId)
    row = {key: None if value == "" else value for key, value in rows[index].items()}
    line = index + 2  # All records in the pinned CSV occupy a single line.
    note = notes[poolId]
    sample = _production(note["production"])
    return {
        "schemaVersion": "tiber_rookie_packet_v0",
        "status": "available",
        "snapshot": {
            "boardYear": 2027,
            "boardDate": DATE,
            "commit": COMMIT,
            "csvLine": line,
            "scope": "Partial WR watchlist. Proposals only. Row order carries no rank.",
            "reviewTarget": "2026-12-25",
            "reviewMode": "manual",
        },
        "row": row,
        "identity": {
            "scope": "Local board row only. Pool CFBD ID is unverified. Never join by name.",
            "verifiedSharedId": None,
            "sleeperId": None,
            "joinAllowed": False,
        },
        "entry": {
            "report": note["entry"],
            "sources": note["entryLinks"],
            "ordinaryEarliestYear": note["ordinaryEarliestYear"],
            "verifiedDeclaration": None,
            "nflApproval": None,
            "verifiedDraftEligibility": None,
        },
        "research": {
            "production": sample,
            "finding": note["finding"],
            "sources": note["evidenceLinks"],
            "nextQuestion": note["nextQuestion"],
            "filmCheck": (
                "Compare receiver-created openings with scheme and coverage. Include losses "
                "and untargeted routes where visible. Leave unseen reps unassessed."
            ) if sample is not None else None,
            "limit": (
                "Descriptive only. No route or separation grade." if sample is not None else
                "Outside the two-player production comparison."
            ),
        },
        "sources": {
            "csv": f"{BOARD}/{DATE}.csv#L{line}",
            "board": f"{BOARD}/README.md",
            "merge": f"{REPO}/pull/322",
            "study": row["research_update"],
            "receipt": RECEIPT,
            "discoveryPool": f"{RAW}/2027_shadow_pool.json",
            "manualSeed": f"{RAW}/2027_watchlist_seed.json",
        },
    }
