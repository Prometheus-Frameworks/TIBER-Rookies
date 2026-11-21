"""Locate the original context input for two frozen 2026 export runs."""

from pathlib import Path
import subprocess

CONTEXT_PATH = "data/processed/2026_prospect_context.json"
# This retained Git revision contains the bytes recorded in both manifests.
CONTEXT_COMMIT = "297d11ea4a501c4950da4b348192978ea17b881d"
FROZEN_EXPORTS = (
    (
        "exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json",
        "rookie-alpha-2026-2026-06-14T13:05:39+00:00",
    ),
    *(
        (
            f"exports/{stage}/rookie-transition-profile/2026_rookie_transition_profile_v0.json",
            "rookie-transition-profile-2026-2026-07-10T12:00:00+00:00",
        )
        for stage in ("candidate", "promoted")
    ),
)


def frozen_context_bytes(
    repo_root: Path, export_path: Path, manifest_path: Path, run_id: object, input_path: str
) -> bytes | None:
    """Return historical bytes for the named run, or None for normal disk validation."""
    if input_path != CONTEXT_PATH:
        return None
    if not any(
        run_id == frozen_run_id
        and export_path.resolve() == (repo_root / path)
        and manifest_path.resolve() == (repo_root / path).with_name("2026_manifest.json")
        for path, frozen_run_id in FROZEN_EXPORTS
    ):
        return None

    try:
        return subprocess.run(
            ["git", "-C", str(repo_root), "--no-replace-objects", "cat-file",
             "blob", f"{CONTEXT_COMMIT}:{CONTEXT_PATH}"],
            check=True,
            capture_output=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError(
            f"Frozen input {CONTEXT_PATH} is unavailable at Git commit {CONTEXT_COMMIT}; "
            "use a checkout containing that commit."
        ) from exc
