# TIBER-Rookies

> **[TIBER Now — what works, what we’re building, and what’s still conceptual](https://github.com/Prometheus-Frameworks/TIBER-Fantasy/blob/main/docs/TIBER_NOW.md)**

TIBER-Rookies is the **authoritative Rookie Alpha producer lab** and now also has a **minimal standalone static runtime** so the rookie prototype can be deployed independently (including Railway).

It is intentionally not a full draft room, not a live backend, and not a runtime dependency for TIBER-Fantasy.

[**2027 NFL Draft working board**](docs/2027-draft-board/README.md) · WR profiles, entry status and dated research snapshots. The board is under review and carries no Rookie Alpha grades.

## External source hygiene

TIBER-Rookies uses external analyst commentary only as qualitative context unless explicit written permission/licensing is documented. Do not scrape, copy, store, or model on third-party proprietary/paywalled analyst content.

See [docs/legal/external-source-hygiene-policy.md](docs/legal/external-source-hygiene-policy.md) for full requirements.

Processed draft-result sourcing and exception handling follow the [draft-results provenance protocol](docs/draft-results-provenance.md).

## Draft-week readiness (March 27, 2026)

This repository is **draft-week ready for promoted artifact handoff** when an operator can complete the documented 2026 rehearsal path:

1. generate the promoted artifact set,
2. validate the artifact + manifest,
3. verify standalone TIBER-Rookies routes and smoke checks,
4. manually hand those same files to TIBER-Fantasy ingest,
5. verify `/rookies` in TIBER-Fantasy after ingest.

What is still manual on purpose:

- cross-repo file transfer from TIBER-Rookies to TIBER-Fantasy,
- running TIBER-Fantasy-side ingest/verification commands,
- final production promotion decision by operator.

## Operator quickstart (2026)

Run from repository root:

```bash
npm run ops:rehearse-2026
```

Expected output signals:

- generated artifact files are listed under `exports/promoted/rookie-alpha/`,
- validator prints `VALIDATION PASSED`,
- runtime smoke test exits successfully,
- script ends with `Draft-week rehearsal for 2026 completed.`

For deployed URL checks in the same sequence:

```bash
RUN_REMOTE_CURLS=1 BASE_URL="https://<deployed-rookies-url>" npm run ops:rehearse-2026
```

## Repository framing

This repo has two intentionally separated layers:

1. **Producer layer (authoritative)**
   - computes the pre-draft Rookie Alpha model (`v0`)
   - emits promoted JSON/CSV plus a reproducibility manifest
   - supports validation before downstream ingest
2. **Standalone static lab layer (deployable)**
   - serves static rookie surfaces from existing artifact-backed files
   - provides gallery, board, detail, compare, shortlist queue, queue import/export, and local note/tag behavior
   - does not recompute model logic at request time

## Current capabilities

### Producer + contract capabilities

- Standalone promoted export pipeline via `scripts/compute_rookie_alpha.py`
- Promoted artifact set per season:
  - `exports/promoted/rookie-alpha/{season}_rookie_alpha_predraft_v0.json`
  - `exports/promoted/rookie-alpha/{season}_rookie_alpha_predraft_v0.csv`
  - `exports/promoted/rookie-alpha/{season}_manifest.json`
- Manifest + validation contract documented in `docs/export-contract.md`
- Consumer ingest gate helper: `scripts/validate_promoted_export.py`
- Producer-only prospect discovery: `scripts/discover_shadow_pool.py` builds/refreshes `data/raw/2027_shadow_pool.json` from CFBD FBS rosters and production for WR/RB/TE/QB. These are candidates, not Rookie Alpha inputs; promotion remains an operator decision. See [implementation status and remaining design](docs/prospect-discovery-pipeline-design.md) for eligibility and artifact validation limits.
- Local CFBD response cache: `scripts/cfbd_cache.py` reuses responses at integrated call sites under gitignored `.cfbd_cache/`. It has no automatic expiry; cache reuse does not establish source freshness. Keep raw responses local and out of version control.

### Standalone rookie lab capabilities

- Runtime entrypoint: `runtime-server.js` (small Node HTTP static server)
- Health endpoint: `GET /health`
- Root redirect: `/` → `/cards/rookies/board/index.html`
- Served rookie surfaces:
  - `/cards/rookies/index.html`
  - `/cards/rookies/board/index.html`
  - `/cards/rookies/player.html?slug=<player_id>`
  - `/cards/rookies/compare/index.html?left=<slug>&right=<slug>`
- Browser-local shortlist queue (`localStorage`) with add/remove/reorder/import/export and local note/tag annotations

## Repository layout

- `README.md`
- `runtime-server.js`
- `package.json`
- `railway.json`
- `docs/`
  - `architecture.md`
  - `export-contract.md`
  - `rookie-card-prototype.md`
  - `tiber-fantasy-consumer-contract.md`
  - `runbooks/standalone-railway-rookie-lab.md`
  - `runbooks/draft-week-handoff-2026.md`
- `scripts/`
  - `compute_rookie_alpha.py`
  - `discover_shadow_pool.py`
  - `cfbd_cache.py`
  - `validate_promoted_export.py`
  - `rehearse_draft_week_handoff_2026.sh`
- `lib/rookies/`
  - mapping/adaptation and prototype helpers
- `cards/rookies/`
  - static gallery/board/detail/compare surfaces
- `data/raw/`
  - canonical combine inputs projected from the 2026 real seed pool
  - `2027_shadow_pool.json` — producer-only discovery candidates, separate from canonical model inputs
- `data/processed/`
  - canonical production + draft-capital-proxy inputs aligned to the same 2026 real seed pool
  - optional deterministic context scaffold (`2026_prospect_context.json`) for additive translation/evidence enrichment
- `exports/promoted/rookie-alpha/`
  - generated promoted outputs

## Current model implementation (pre-draft v0)

Base score weights:

- **Resolved athletic input 35%**
- **Production 45%**
- **Draft capital proxy 20%**
- **No standalone age-at-entry term**; age-adjusted production can contribute through the production input.

The final score also reflects the producer's existing production transformations, fallback rules, and post-score bonuses.

The promoted exports are labeled `pre-draft v0` and carry `model_version: rookie-alpha-predraft-v0.5.0`. This version reports both raw and evidence-capped positional consensus deltas. See the [promoted export contract](docs/export-contract.md) for the JSON fields, ordered CSV header, and manifest.

## 2026 temporary pre-draft draft-capital proxy conversion

For the real 2026 seed pool, `draft_capital_proxy_0_100` is currently a temporary pre-draft proxy derived from seeded `big_board_rank` values (not true NFL draft capital outcomes).

Deterministic conversion bands:

- ranks `1–10` → `95`
- ranks `11–20` → `85`
- ranks `21–32` → `75`
- ranks `33–50` → `65`
- ranks `51–75` → `55`
- ranks `76–100` → `45`
- rank missing or out of range (`>100`) → `null`

This conversion only applies where a seeded `big_board_rank` exists. Missing ranks remain missing for draft-capital proxy.

## Run producer pipeline

```bash
python3 scripts/compute_rookie_alpha.py
```

Optional explicit inputs/outputs:

```bash
python3 scripts/compute_rookie_alpha.py \
  --season 2026 \
  --combine-input data/raw/2026_combine_results.json \
  --production-input data/processed/2026_college_production.json \
  --draft-proxy-input data/processed/2026_draft_capital_proxy.json \
  --context-input data/processed/2026_prospect_context.json \
  --output-json exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json \
  --output-csv exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.csv \
  --output-manifest exports/promoted/rookie-alpha/2026_manifest.json
```

## Validate promoted export before ingest

```bash
python3 scripts/validate_promoted_export.py \
  --export-json exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json \
  --manifest exports/promoted/rookie-alpha/2026_manifest.json
```

Validation checks field presence, metadata consistency, hashes, and row-count expectations.


## Devy signal discovery foundation

TIBER-Devy is an additive signal-discovery layer for prospects whose Rookie Alpha
inputs are not stable enough for deterministic scoring. It models development
horizon, lifecycle stage, development tags, and uncertainty/actionability bands;
it does not produce rankings, predictive ML, future NFL draft capital, or
precision grades.

Canonical definitions and validation live in `scripts/devy_signal_registry.py`.
The fixture-only registry at `data/fixtures/devy_prospect_registry_v0_fixture.json`
uses illustrative placeholder rows to validate schema behavior without creating
unsourced player facts. Run:

```bash
python3 scripts/devy_signal_registry.py --registry data/fixtures/devy_prospect_registry_v0_fixture.json
```

See `docs/devy-signal-discovery.md` for the lifecycle vocabulary, horizon logic,
and guardrails that keep 2029-type long-horizon assets from being treated as
next-cycle rookie prospects.

The real seed watchlist (`data/devy/devy_seed_watchlist_2026.json`) is a curated
non-promoted discovery artifact with an artifact-level `intake_audit` trail
(issue/PR lineage, intake method, validator command, and downstream block status).



## Monthly Devy roster pulse (candidate delta, discovery-only)

The `monthly_devy_roster_pulse` lane is a quarantined discovery workflow that
surfaces roster/program/class-context deltas for operator review. It does **not**
mutate the curated seed watchlist automatically and is blocked from Rookie Alpha,
NFL scoring, FORGE, Point Prediction, and TIBER-Fantasy active NFL surfaces.

Validate the pulse artifact with:

```bash
python3 scripts/validate_devy_roster_pulse.py --artifact data/devy/monthly_pulse/devy_roster_pulse_2026_05.json
```

## Parallel ML evaluation lane (phase 1, experimental)

This repo now includes an **experimental parallel ML lane** that evaluates rookie hit probabilities from historical labeled rows. It is strictly additive and does **not** replace deterministic Rookie Alpha scoring.

**This lane is not a promoted model.** Its outputs are fixture-fed experimental
evaluation artifacts: the probability-shaped fields (`hit_probability`,
`miss_probability`, `model_confidence`, and the `heldout_probabilities.*` exports)
are **not calibrated probabilities**, not forecasts, and confer **no promotion
eligibility**. Do not surface them to users as probabilities or consume them in any
promoted, Forecast, or Fantasy contract. Issue #286 (WP-2) moved the lane out of
`exports/promoted/`; see
[the migration record](docs/migrations/2026-08-23-rookie-ml-lane-demotion.md).

Run from repo root:

```bash
python3 scripts/compute_rookie_ml_lane.py
```

Output defaults to `runs/rookie-ml-lane/` (gitignored), alongside a generated
`experimental_status_v0.json` status sidecar carrying those semantics.

There are two distinct things here, and they are deliberately kept apart:

- **The frozen migration archive**, `exports/experimental/rookie-ml-lane/` — the nine
  artifacts pinned byte-for-byte to the authorized base commit, plus the sidecar that
  binds them to their old promoted path. Immutable and committed. The producer
  **refuses** to write here; a run would overwrite the historical bytes and strip the
  migration record.
- **Generated runs**, `runs/rookie-ml-lane/` — whatever the producer writes today.
  Mutable, never committed, validated on their own terms.

Writing this lane into `exports/promoted/` or into the frozen archive is refused
outright, before anything is written:

- `historical_outcomes_canonical.json`
- `historical_label_provenance_report.json`
- `historical_feature_consistency_report.json`
- `historical_class_coverage_report.json`
- `historical_position_slices_report.json`
- `historical_labeled_dataset.json` / `.csv`
- `feature_table.json`
- `dataset_diagnostics.json`
- `feature_coverage_report.json`
- `feature_importance_report.json`
- `evaluation_report.json`
- `heldout_probabilities.json` / `.csv`
- `experimental_status_v0.json` (governed status sidecar)

Validate a generated run:

```bash
python3 scripts/validate_experimental_integrity.py --run-dir runs/rookie-ml-lane
```

Run validation checks the recorded SHA-256 and byte size of every generated file,
walks the run directory recursively, and cross-checks the result against the
expected artifact universe pinned in the validator. The run sidecar inventories
its own output, so on its own it is a self-declaring record; the pinned universe
is what stops a stale or injected file being legitimized just by appearing in it.

For the same reason the producer requires a **fresh destination** and refuses a
non-empty one. To re-run into the same directory:

```bash
python3 scripts/compute_rookie_ml_lane.py --replace-run
```

`--replace-run` clears a previous run, but only when the directory is
demonstrably an **exact, valid prior run** of this producer: the file set matches
the expected universe exactly, there are no subdirectories, and the run still
passes `validate_generated_run()`. Classification is entirely read-only, so
anything missing, tampered, nested, or unexpected refuses with the directory
**byte-for-byte unchanged**.

Replacement is a transaction. Every run generates into a fresh
`<output-dir>.staging` sibling and the staged run must validate before it may
replace anything; only then are the old and new directories swapped by rename.
An invalid holdout year, a missing or malformed input, a modelling error, or a
staged-validation failure therefore leaves an existing run exactly as it was —
the operator never trades a working run for a failed command.

The swap is a **compare-and-swap**, not an overwrite. Classification runs before
generation, so commit re-proves its authorization first: an absent destination
must still be unoccupied, an empty one must still be empty, and an authorized
prior run is moved aside and then compared against the recorded snapshot —
paths, SHA-256, sizes, subdirectories — and re-validated before it is discarded.
A file that arrived during generation, a byte edit, or a wholesale directory swap
all refuse with **both** directories intact. Nothing is deleted merely because it
occupies the destination.

Failure modes are explicit rather than silent:

| Failure | Outcome |
| --- | --- |
| Move-aside rename fails | Nothing has been touched; the error propagates |
| Staged-install rename fails | Prior run is renamed back, staged run preserved |
| Rollback itself fails | Exits with both paths named; nothing deleted, manual `mv` required |
| `.previous` cleanup fails | Swap already succeeded; warns on stderr and exits 0, leaving the superseded copy to delete by hand |

The candidate's identity is fixed **before** staged validation reads it, and
re-proven after: one snapshot brackets the validation interval, and a mismatch
refuses with the candidate preserved — so the validation verdict provably
describes the bytes that commit installs. (A mutate-and-revert race entirely
inside the interval is beneath the bracket's resolution; the post-install
re-validation bounds it, so the installed bytes always pass validation at the
installed boundary and always equal the bracketing snapshot.)

Two authorizations meet at the swap, and both are re-proven rather than assumed:
the destination must still be what classification saw, **and** the installed run
must be the exact bytes that passed staged validation. Staging is re-checked
immediately before the destination is touched — so a known-bad candidate never
puts the destination through a rename cycle — and the *installed* directory is
compared against the validated snapshot and re-validated before the superseded
copy is discarded. Drift at either point restores the destination to its
authorized state and preserves the rejected candidate at `<output-dir>.staging`.

Staging has two distinct lifecycles, and the boundary is the point at which it
becomes valuable. A failure during generation, writing, or staged validation
removes the staging directory — it holds an incomplete or invalid run and is
worth nothing. Once the staged run has *passed* validation it is a complete
candidate, so every commit refusal or failed swap leaves it in place, and the
paths named in those messages are paths that still exist after the command
exits.

The evaluator uses time-aware draft-class splits, logistic baselines, required feature-subset baselines, and non-ML baseline comparisons.

Demotion did not remove these artifacts from integrity coverage. The frozen archive
is validated by `scripts/validate_experimental_integrity.py`, which enforces a
registry/disk digest bijection, a code-pinned inventory of the frozen historical
bytes, and a status contract whose governance fields — family, lane, calibration and
promotion claims, migration provenance, and the exact warning text — are all pinned
in validator code rather than in the editable registry:

```bash
python3 scripts/validate_experimental_integrity.py
```

### Historical truth layer checklist (inspect before trusting ML metrics)

Use the artifacts above to decide whether the lane is trustworthy enough to keep iterating. The intent is explicit, provenance-aware historical truth, not extra model complexity:

- **Canonical outcomes first:** inspect `historical_outcomes_canonical.json` to verify each player row has explicit by-year-3 outcome fields, a canonical hit label, an outcome bucket, and `label_source_fields_used`.
- **Label provenance honesty:** inspect `historical_label_provenance_report.json` for row counts by label source, position+source breakdown, weak fallback usage counts, and unresolved-canonical-label counts.
- **Feature consistency + fallback visibility:** inspect `historical_feature_consistency_report.json` for feature availability by year/position/(position+year), plus fallback/proxy usage counts for derived fields.
- **Class coverage realism:** inspect `historical_class_coverage_report.json` for usable rows and thin cohorts by draft year, position, and year+position, including rows with strong feature completeness and rows surviving split filters.
- **Position readiness slices:** inspect `historical_position_slices_report.json` for WR/RB/TE/QB labeled counts, canonical outcome counts, feature completeness, hit rate, draft year representation, and warnings.

- **Historical data volume:** open `dataset_diagnostics.json` for total labeled rows, rows by position/year, split counts, and hit rates.
- **Feature completeness:** open `feature_coverage_report.json` for per-feature null/non-null counts plus coverage by position and draft year.
- **Thin-data warnings:** `evaluation_report.json` includes `dataset_warnings`, `historical_truth_summary`, and `missingness_summary` (including warnings for weak label provenance, sparse positions, and frequent fallback usage).
- **Position stability:** check `test_by_position` metrics (WR/RB/TE/QB) under each model and non-ML baseline in `evaluation_report.json`.
- **Draft-capital dominance:** inspect `draft_capital_dominance_check` in `evaluation_report.json` to see test PR-AUC deltas between `logistic_full` and:
  - `draft_capital_only`
  - `draft_capital_plus_production`
  - `deterministic_grade_only`
- **Coefficient interpretability:** use `feature_importance_report.json` for coefficient sign, absolute magnitude ranking, and normalized importance ordering for `logistic_full`.

If warnings indicate very sparse position slices, weak feature coverage, or tiny pre-holdout history, treat the ML lane as directional diagnostics rather than production-grade forecasting.

## Run standalone static lab locally

Requires Node.js 20+.

```bash
npm start
```

Then open:

- `http://localhost:3000/` (redirects to rookie board)
- `http://localhost:3000/cards/rookies/index.html`
- `http://localhost:3000/cards/rookies/board/index.html`
- `http://localhost:3000/cards/rookies/player.html?slug=wr-jordyn-tyson`
- `http://localhost:3000/cards/rookies/compare/index.html?left=wr-jordyn-tyson&right=te-kenyon-sadiq`
- `http://localhost:3000/health`

## Railway deploy contract

This repo is Railway-ready with an explicit start contract:

- `package.json` script: `npm start`
- runtime binds to `PORT` from environment
- `railway.json` sets:
  - `startCommand: npm start`
  - `healthcheckPath: /health`

Deployment flow:

1. Create a Railway project from this repo.
2. Ensure Node 20+ runtime.
3. Deploy with default command (`npm start`).
4. Verify `/health` and rookie routes after deploy.

See the operator runbooks:

- `docs/runbooks/standalone-railway-rookie-lab.md`
- `docs/runbooks/draft-week-handoff-2026.md`

## Current limitations

- Model is still **pre-draft v0** (no landing-spot or NFL transition phase yet).
- 2026 canonical inputs are aligned to the **24-player real seed pool**, not synthetic placeholder identities.
- 2026 remains **proxy-limited** (college production and draft capital are normalized proxy inputs, not final NFL outcomes).
- Missing `production_score_0_100` values are expected for some players in this phase; identity alignment does not imply production-score completeness.
- Queue is **browser-local only** (no auth, no multi-device sync, no league persistence).
- Runtime is intentionally **static-only** (no database, no model recompute, no live room).
- Surface richness depends on available promoted/source artifact fields.
- Missing player identity/context fields can still produce deterministic fallback states.

## TIBER-Fantasy handoff stance

TIBER-Fantasy (or any downstream consumer) should ingest promoted exports as versioned artifacts. It should not treat this repository as a live runtime dependency.

See:

- `docs/architecture.md`
- `docs/export-contract.md`
- `docs/tiber-fantasy-consumer-contract.md`
- `docs/runbooks/draft-week-handoff-2026.md`
- `docs/rookie-card-prototype.md`

## Historical comps foundation (producer-only scaffold)

This repo now includes a **producer-only historical comps foundation lane** with no UI integration in this phase.

Canonical scaffold files:

- `data/historical/README.md`
- `data/historical/historical_prospect_features.schema.md`
- `data/historical/historical_prospect_features.sample.json`
- `data/historical/historical_player_outcomes.sample.json`
- `docs/historical-comps-contract.md`

Run the historical comps producer with sample scaffold data:

```bash
python3 scripts/compute_historical_comps.py \
  --rookie-export exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json \
  --historical-features data/historical/historical_prospect_features.sample.json \
  --historical-outcomes data/historical/historical_player_outcomes.sample.json \
  --output-json exports/promoted/historical-comps/2026_historical_comps_v0.json \
  --comp-mode talent_comp
```

If outcomes are not yet locally populated:

```bash
python3 scripts/compute_historical_comps.py \
  --historical-outcomes data/historical/local_historical_player_outcomes.json \
  --allow-missing-outcomes
```

Emitted artifact path:

- `exports/promoted/historical-comps/{season}_historical_comps_v0.json`

Notes:

- Sample historical files are scaffold fixtures, not a complete historical warehouse.
- The committed `exports/promoted/historical-comps/2026_historical_comps_v0.json` is also sample/scaffold output generated from those fixtures.
- Local operators can replace sample files with real locally prepared historical datasets that satisfy the documented schema and contract.
- UI integration for comp pills/card surfaces is intentionally out of scope for this PR.
