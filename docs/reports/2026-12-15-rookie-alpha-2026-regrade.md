# Rookie Alpha 2026 regrade without Fantasy Points-linked sources

Date: 2026-12-15
Issue: [TIBER-Rookies #317](https://github.com/Prometheus-Frameworks/TIBER-Rookies/issues/317)
Follows: the 2022-2025 regrade ([`2026-12-15-rookie-alpha-2022-2025-regrade.md`](2026-12-15-rookie-alpha-2022-2025-regrade.md))
Status: draft for independent review; nothing here is merged or activated in production
Machine-readable change log: [`2026-12-15-rookie-alpha-2026-regrade-changes.json`](2026-12-15-rookie-alpha-2026-regrade-changes.json)

## Summary

On December 15, 2026 Joe approved regrading the 2026 class with every Fantasy Points-linked source removed: Fantasy Points itself, Scott Barrett's charting, and X posts that cite either. `AGENTS.md` already keeps Fantasy Points data out of this repository; this change applies that rule to the 2026 inputs and regenerates everything built from them.

- 12 of 48 pre-draft grades changed: 5 went down and 7 went up. Each change is explained below.
- 26 of the 48 board prospects lose research notes, tags and flags that drew on those sources. Their breakout-age fields stay.
- Jeremiyah Love's and Kenyon Sadiq's unverified research inputs are gone with the rest. Love's grade did not move.
- Every 2026 export built from the pre-draft grades was regenerated, and the tests that pinned them were rebound.

The earlier numbers are not republished here, because they were computed with inputs this repository no longer admits. They stay in git at commit `c53b80c1421c1faf51a0919df247267684adfb45` (main after #320), at the same paths.

## Inputs changed

| File | Change |
| --- | --- |
| `data/processed/2026_prospect_context.json` | 37 rows that cited Fantasy Points, Scott Barrett or X research now keep only their breakout-age fields. Evidence summaries, flags, research metrics and exceptional metrics were removed; `evidence_tags` keep only `young_breakout` and `early_declare` where those flags are true; `context_source` records the removal. No earlier version of the file lacked this research, so nothing older could be restored. |
| `data/raw/2026_combine_results.json` | Denzel Boston's three-cone time and its source removed. It came from an X post citing Scott Barrett. |
| `data/processed/2026_draft_capital_proxy.json` | Antonio Williams's `big_board_rank` removed (it came from a Fantasy Points-linked X post). His draft-capital proxy comes from his actual pick and did not change. |
| `data/processed/2026_positional_consensus.json` | The Brett Whitefield big board removed. He is a Fantasy Points analyst. This board feeds only the consensus comparison fields, never the grade. |
| `data/processed/te_production_profiles/te-kenyon-sadiq_career.json` | Deleted. The whole file came from the same X research batch, and nothing reads it. |
| `scripts/compute_rookie_transition_profile.py` | Label text only: "RAS/SPORQ" now reads "RAS" in two athletic labels. No logic changed. |

`scripts/compute_rookie_alpha.py` and every other scoring rule are unchanged.

## Changed grades

Each grade was recomputed with `python3 scripts/compute_rookie_alpha.py --season 2026` from the files bound in `exports/promoted/rookie-alpha/2026_manifest.json`.

| Player | New Alpha | New rank | Direction | Why it moved |
| --- | ---: | ---: | --- | --- |
| Makai Lemon | 71.1894 | 3 | Up | A WR translation penalty read a screen-yard share from the removed research. |
| Denzel Boston | 65.3790 | 8 | Down | Without the removed three-cone time he has no usable RAS, so the producer's neutral athletic default applies (50, confidence 0.5). |
| Eli Stowers | 63.1704 | 9 | Down | The committed export predated #316 and still carried a SPORQ ceiling bonus. The current producer ignores SPORQ. |
| Kenyon Sadiq | 62.3160 | 10 | Down | Same as Stowers: a SPORQ ceiling bonus the current producer no longer applies. |
| Zachariah Branch | 60.5535 | 11 | Up | Same screen-yard-share penalty as Lemon, now gone. |
| Omar Cooper Jr. | 59.4212 | 12 | Up | Same screen-yard-share penalty, now gone. |
| Mike Washington Jr. | 53.9248 | 17 | Up | A production adjustment read context fields from the removed research. |
| Jonah Coleman | 53.7880 | 18 | Down | A ceiling bonus came from two exceptional metrics in the removed research. |
| Germie Bernard | 53.5162 | 20 | Up (small) | Unexpected: WR athletic scores are normalized across the cohort, so removing Boston's three-cone time shifted his RAS slightly. He also now shows a three-cone exceptional metric, with no bonus. |
| Elijah Sarratt | 50.4960 | 26 | Down | A production adjustment read context fields from the removed research. |
| Jadarian Price | 50.3141 | 28 | Up | A production adjustment read context fields from the removed research. |
| Malachi Fields | 46.9911 | 32 | Up (small) | Unexpected: the same cohort normalization as Bernard. |

## Changes outside the 12

| Kind | Rows | What changed |
| --- | ---: | --- |
| Research notes removed | 15 | Evidence summary, tags, flags and context fields; for some also consensus fields and ranks. |
| Consensus and rank | 12 | Positional consensus fields, because one of three boards is gone; for some also ranks. |
| Rank only | 2 | `rookie_alpha_rank` or `talent_rank` and `draft_proxy_delta`, because others moved. |
| Explainer wording only | 5 | The athletic explainer now reads as the current producer writes it. |

The pre-draft manifest changed its `generated_at`, `run_id`, input hashes and output hashes. CSV headers are unchanged. The change log lists all 46 changed rows with their changed fields and current values.

## Downstream exports regenerated

| Export | Rows changed | Note |
| --- | ---: | --- |
| Post-draft Alpha (JSON and CSV) | 9 of 32 | Rebuilt with `build_post_draft_alpha.py`. `missing_baselines` unchanged. |
| Post-draft team context | 32 of 32 | Also catches up a file stale since May: team fields now hold team codes, as the builder writes them, and the Alphas are current. |
| Post-draft role context | 32 of 32 | Also catches up a file stale since May: it now joins the current role-and-opportunity artifacts (23 team role profiles, 16 baselines, 11 opportunity joins), so new role tags appear in the workbench. |
| Transition profile (candidate and promoted) | 48 of 48 | Verification dates moved to this run. Athletic fields follow the new grades; Boston's athletic testing is now unavailable (31 of 48 players have it, was 32). Williams has no big-board rank. |
| Historical comps | 6 of 48 | Boston, Bernard, Fields, Lemon, Cooper and Branch, whose inputs moved. |

The team and role context catch-up is a side effect: those builders had not run since May, so regenerating them from today's post-draft file brings in May-to-December changes that have nothing to do with Fantasy Points.

## What changes on live cards once merged

- Rookie Alpha and rank change for the 12 players above.
- 26 board prospects lose research notes, tags and flags (listed in the change log under research notes removed, plus the regraded rows).
- PPR projections: `data/processed/2026_ppr_projections.json` was not rebuilt (it has been stale since May). The card withholds a projection whose embedded Alpha no longer matches the promoted grade, so six more cards will show no projection: Boston, Stowers, Sarratt, Price, Lemon and Washington. Rebuilding the projections is a separate product decision.
- The workbench shows the refreshed team codes and role tags.

## Bindings coordinated with the regenerated exports

- The frozen-context mechanism from #311 (`scripts/frozen_prospect_context.py`) pinned the old 2026 context bytes for the earlier runs. Both runs it covered are now regenerated against the current context, so the module, its use in two validators, its tests and the CI full-history fetch were removed. The validators now check the current context file's hash, as they do for other seasons.
- `tests/test_validate_rookie_transition_profile.py`: the reviewed-snapshot hashes are re-pinned to this regeneration.
- `exports/promoted_integrity_registry_v0.json`: rebuilt with `scripts/validate_promoted_integrity.py --update` (32 artifacts, 4 families).
- New `tests/test_rookie_alpha_2026_regrade.py`: no restricted source name in the 2026 inputs or exports outside the removal notes, stripped rows keep only breakout fields, the single removed values stay removed, and the pre-draft export reproduces from its bound inputs.
- `docs/reports/2026-07-10-rookie-transition-profile-v0-2-promotion-review.md` gains a dated note that its locked hashes describe the reviewed artifact, not the current file.

## Audit of 2026 inputs and exports

The 2026 inputs and every 2026 promoted and candidate export were searched for Fantasy Points, Scott Barrett, the X research accounts, SPORQ, Hudl and Whitefield, whether or not a field affects a score. After this change the only hits are the removal notes that say why a value is gone.

Still open on #317:

- `data/processed/2026_age_adjusted_production.json` was built in May from the earlier context. It names no restricted source, and the grade reads it. Rebuilding it from the cleaned context would drop a teammate flag for KC Concepcion and Carnell Tate and could move their grades.
- About 25 clean context rows carry first-down-per-route-run values labelled `manual_seed_2026`, and Dae'Quan Wright has percentiles labelled `notes_2026-04-22 (TIBER review batch)`. Neither names Fantasy Points, but their origin is not recorded.
- `historical_class_comparison.{json,csv}`: stale and unread, as noted in the 2022-2025 report.
- The 2023 reconstruction outputs still name the metric, as noted in the 2022-2025 report.
- Dormant code and text: SPORQ handling in `scripts/compute_rookie_alpha.py`, the `ATH (SPORQ)` label in `lib/rookies/mapRookieToCard.js`, a comment in `components/rookies/RookieBoardRow.js`, and mentions in older docs. None carries a value.

## Checks

| Command | Result |
| --- | --- |
| `python3 -m py_compile scripts/*.py` | exit 0 |
| `python3 -m pytest tests -q` | 752 passed, 741 subtests passed |
| `python3 scripts/validate_promoted_export.py` for 2022-2026 | VALIDATION PASSED for each |
| `python3 scripts/validate_rookie_transition_profile.py` (promoted and candidate) | PASSED |
| `python3 scripts/validate_promoted_integrity.py` | PASSED, 32 artifacts across 4 families |
| `python3 scripts/validate_experimental_integrity.py` | PASSED |
| `python3 scripts/build_2024_reconstruction.py --check` | exit 0 |
| `python3 scripts/validate_2023_input_integrity.py` | PASSED |
| `npm run test:runtime-smoke`, `test:card-disclosure`, `test:csv-export` | 1, 39 and 72 passed, 0 failed |
