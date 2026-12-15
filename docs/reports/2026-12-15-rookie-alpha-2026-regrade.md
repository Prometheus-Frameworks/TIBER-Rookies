# Rookie Alpha 2026 regrade without Fantasy Points-linked sources

Date: 2026-12-15
Issue: [TIBER-Rookies #317](https://github.com/Prometheus-Frameworks/TIBER-Rookies/issues/317)
Follows: the 2022-2025 regrade ([`2026-12-15-rookie-alpha-2022-2025-regrade.md`](2026-12-15-rookie-alpha-2022-2025-regrade.md))
Status: draft for independent review; nothing here is merged or activated in production
Machine-readable change log: [`2026-12-15-rookie-alpha-2026-regrade-changes.json`](2026-12-15-rookie-alpha-2026-regrade-changes.json)

## Summary

On December 15, 2026 Joe approved regrading the 2026 class with every Fantasy Points-linked source removed: Fantasy Points itself, Scott Barrett's charting, and X posts that cite either. `AGENTS.md` already keeps Fantasy Points data out of this repository; this change applies that rule to the 2026 inputs and regenerates everything built from them.

- 21 of 48 pre-draft grades changed: 5 went down and 16 went up. Each change is explained below.
- 27 of the 48 board prospects lose research notes, tags and flags that drew on those sources, or that cite values from them. Their breakout-age fields stay only where `compute_breakout_age.py` reproduces them from college production.
- The cached age-adjusted production file, which Rookie Alpha blends into production, is rebuilt from the cleaned context, so removed fields can't reach the grades through it.
- Jeremiyah Love's and Kenyon Sadiq's unverified research inputs are gone with the rest. Love's grade did not move.
- Every 2026 export built from the pre-draft grades was regenerated, and the tests that pinned them were rebound.

The earlier numbers are not republished here, because they were computed with inputs this repository no longer admits. They stay in git at commit `c53b80c1421c1faf51a0919df247267684adfb45` (main after #320), at the same paths.

## Inputs changed

| File | Change |
| --- | --- |
| `data/processed/2026_prospect_context.json` | 37 rows that cited Fantasy Points, Scott Barrett or X research now keep only their breakout-age fields. Evidence summaries, flags, research metrics and exceptional metrics were removed; `evidence_tags` keep only `young_breakout` and `early_declare` where those flags are true; `context_source` records the removal. Breakout fields stay only where `compute_breakout_age.py` (run on a copy, since it rewrites the file to its 48 players) reproduces them: Jordyn Tyson's breakout age is now 20 as the builder computes it, Kenyon Sadiq has none, six rows the builder doesn't cover (Tanner Koziol and five WRs off the board) have theirs cleared, and the three stored breakout ratings and labels, all on research rows, are cleared. No earlier version of the file lacked this research, so nothing older could be restored. Dae'Quan Wright's row gets the same treatment: its notes name no restricted source, but they compare him with Kenyon Sadiq's career values from the removed research and carry percentiles of unrecorded origin, so they may draw on Fantasy Points-linked sources and are left out until their source is known. |
| `data/processed/2026_age_adjusted_production.json` | Rebuilt with `scripts/compute_age_adjusted_production.py` from the cleaned context. It had last been built in May and still applied a teammate breakout adjustment for KC Concepcion and Carnell Tate from the removed research, along with the research breakout values above. 26 of 100 rows change. |
| `data/raw/2026_combine_results.json` | Denzel Boston's three-cone time and its source removed. It came from an X post citing Scott Barrett. |
| `data/processed/2026_draft_capital_proxy.json` | Antonio Williams's `big_board_rank` removed (it came from a Fantasy Points-linked X post). His draft-capital proxy comes from his actual pick and did not change. |
| `data/processed/2026_positional_consensus.json` | The Brett Whitefield big board removed. He is a Fantasy Points analyst. Antonio Williams also removed from the combined big board, which is derived from the draft proxy's big-board ranks and still carried his removed rank (Codex review); the WRs ranked after him move up one positional rank. This file feeds only the consensus comparison fields, never the grade. |
| `data/processed/te_production_profiles/te-kenyon-sadiq_career.json` | Deleted. The whole file came from the same X research batch, and nothing reads it. |
| `scripts/compute_rookie_transition_profile.py` | Label text only: "RAS/SPORQ" now reads "RAS" in two athletic labels. No logic changed. |

`scripts/compute_rookie_alpha.py` and every other scoring rule are unchanged.

## Changed grades

Each grade was recomputed with `python3 scripts/compute_rookie_alpha.py --season 2026` from the files bound in `exports/promoted/rookie-alpha/2026_manifest.json`.

Most WR grades rose for one shared reason. Age-adjusted production is scaled so the top WR scores 100. KC Concepcion stays at the top, but his raw score falls once the teammate adjustment from the removed research is gone, so every other WR's scaled score rises. Concepcion's and Tate's own grades don't change, because their place on the scale holds.

| Player | New Alpha | New rank | Direction | Why it moved |
| --- | ---: | ---: | --- | --- |
| Makai Lemon | 74.1054 | 2 | Up | WR scale, and a translation penalty that read a screen-yard share from the removed research is gone. |
| Jordyn Tyson | 70.3670 | 4 | Up | WR scale. His breakout age is now the builder's 20, later than the removed research had it, which pulls the other way but less. |
| Denzel Boston | 67.7010 | 5 | Up | WR scale. Without the removed three-cone time he has no usable RAS, so the producer's neutral athletic default applies (50, confidence 0.5), which pulls the other way. |
| Zachariah Branch | 63.5505 | 9 | Up | WR scale, and the same screen-yard-share penalty as Lemon is gone. |
| Eli Stowers | 63.1704 | 10 | Down | The committed export predated #316 and still carried a SPORQ ceiling bonus. The current producer ignores SPORQ. |
| Kenyon Sadiq | 62.6400 | 11 | Down | Same SPORQ ceiling bonus as Stowers, now gone. His age-adjusted production moves slightly with his breakout values and TE profile removed. |
| Omar Cooper Jr. | 61.1222 | 12 | Up | WR scale, and the same screen-yard-share penalty is gone. |
| Chris Bell | 58.5280 | 14 | Up | WR scale. |
| Antonio Williams | 56.8140 | 15 | Up | WR scale. |
| De'Zhaun Stribling | 56.4178 | 16 | Up | WR scale. |
| Ted Hurst | 55.1930 | 17 | Up | WR scale. |
| Germie Bernard | 55.0822 | 18 | Up | WR scale. Removing Boston's three-cone time also shifts the WR athletic cohort, so his RAS rises slightly, and he now shows a three-cone exceptional metric with no bonus. |
| Mike Washington Jr. | 53.9248 | 19 | Up | A production adjustment read context fields from the removed research. |
| Chris Brazzell II | 53.8080 | 20 | Up | WR scale. |
| Jonah Coleman | 53.7880 | 21 | Down | A ceiling bonus came from two exceptional metrics in the removed research. |
| Elijah Sarratt | 51.7110 | 24 | Down | A production adjustment read context fields from the removed research; the WR scale offsets part of it. |
| Jadarian Price | 50.3141 | 27 | Up | A production adjustment read context fields from the removed research. |
| Malachi Fields | 48.0171 | 29 | Up | WR scale and the same athletic cohort shift as Bernard. |
| Dae'Quan Wright | 47.3425 | 32 | Down | A ceiling bonus came from two exceptional metrics in his unverified notes, now left out. |
| Brenen Thompson | 44.9210 | 34 | Up | WR scale. |
| Kevin Coleman Jr. | 44.3042 | 35 | Up | WR scale. |

## Changes outside the 21

| Kind | Rows | What changed |
| --- | ---: | --- |
| Research notes removed | 8 | Evidence summary, tags, flags and context fields; for some also consensus fields and ranks. Includes Concepcion and Tate, whose grades hold. |
| Consensus and rank | 11 | Positional consensus fields, because one of three boards is gone; for some also ranks. |
| Rank only | 1 | `rookie_alpha_rank` or `talent_rank` and `draft_proxy_delta`, because others moved. |
| Explainer wording only | 5 | The athletic explainer now reads as the current producer writes it. |

The pre-draft manifest changed its `generated_at`, `run_id`, input hashes and output hashes. CSV headers are unchanged. The change log lists all 46 changed rows with their changed fields and current values.

## Downstream exports regenerated

| Export | Rows changed | Note |
| --- | ---: | --- |
| Post-draft Alpha (JSON and CSV) | 15 of 32 | Rebuilt with `build_post_draft_alpha.py`. `missing_baselines` unchanged. |
| Post-draft team context | 32 of 32 | Also catches up a file stale since May: team fields now hold team codes, as the builder writes them, and the Alphas are current. |
| Post-draft role context | 32 of 32 | Also catches up a file stale since May: it now joins the current role-and-opportunity artifacts (23 team role profiles, 16 baselines, 11 opportunity joins), so new role tags appear in the workbench. |
| Transition profile (candidate and promoted) | 48 of 48 | Verification dates moved to this run. Athletic fields follow the new grades; Boston's athletic testing is now unavailable (31 of 48 players have it, was 32). Williams has no big-board rank. |
| Historical comps | 10 of 48 | Sadiq, Boston, Stribling, Bernard, Kevin Coleman Jr., Lemon, Fields, Cooper, Hurst and Branch, whose inputs moved. |

The team and role context catch-up is a side effect: those builders had not run since May, so regenerating them from today's post-draft file brings in May-to-December changes that have nothing to do with Fantasy Points.

## What changes on live cards once merged

- Rookie Alpha and rank change for the 21 players above.
- 27 board prospects lose research notes, tags and flags (listed in the change log under research notes removed, plus the regraded rows).
- PPR projections: `data/processed/2026_ppr_projections.json` was not rebuilt (it has been stale since May). The card withholds a projection whose embedded Alpha no longer matches the promoted grade, so ten more cards will show no projection (Thompson, Bell, Brazzell, Boston, Stowers, Sarratt, Price, Tyson, Lemon and Washington), and Antonio Williams's projection matches again and comes back. Rebuilding the projections is a separate product decision.
- The workbench shows the refreshed team codes and role tags.

## Bindings coordinated with the regenerated exports

- The frozen-context mechanism from #311 (`scripts/frozen_prospect_context.py`) pinned the old 2026 context bytes for the earlier runs. Both runs it covered are now regenerated against the current context, so the module, its use in two validators, its tests and the CI full-history fetch were removed. The validators now check the current context file's hash, as they do for other seasons.
- `tests/test_validate_rookie_transition_profile.py`: the reviewed-snapshot hashes are re-pinned to this regeneration.
- `exports/promoted_integrity_registry_v0.json`: rebuilt with `scripts/validate_promoted_integrity.py --update` (32 artifacts, 4 families).
- New `tests/test_rookie_alpha_2026_regrade.py`: the combined big board matches the cleaned big-board ranks, no restricted source name in the 2026 inputs or exports outside the removal notes, the 38 stripped rows (the 37 plus Wright) keep only breakout fields and no stored rating, the single removed values stay removed, the age-adjusted production file reproduces from the cleaned context, and the pre-draft export reproduces from its bound inputs.
- `tests/test_build_post_draft_alpha.py`: Jordyn Tyson's pinned pre- and post-draft Alpha follow his regrade; his post-draft delta is unchanged.
- `docs/reports/2026-07-10-rookie-transition-profile-v0-2-promotion-review.md` gains a dated note that its locked hashes describe the reviewed artifact, not the current file.

## Audit of 2026 inputs and exports

The 2026 inputs and every 2026 promoted and candidate export were searched for Fantasy Points, Scott Barrett, the X research accounts, SPORQ, Hudl and Whitefield, whether or not a field affects a score. After this change the only hits are the removal notes that say why a value is gone.

Still open on #317:

- About 25 context rows carry first-down-per-route-run values labelled `manual_seed_2026`. They name no restricted source, but their origin is not recorded. Wright's notes, which had the same problem and fed his grade, are now left out; if an allowed source turns up, they can come back in a separate change.
- The WR route, QB and RB play profiles that feed age-adjusted production name no restricted source; their own provenance was not re-traced here.
- `historical_class_comparison.{json,csv}`: stale and unread, as noted in the 2022-2025 report.
- The 2023 reconstruction outputs still name the metric, as noted in the 2022-2025 report.
- Dormant code and text: SPORQ handling in `scripts/compute_rookie_alpha.py`, the `ATH (SPORQ)` label in `lib/rookies/mapRookieToCard.js`, a comment in `components/rookies/RookieBoardRow.js`, and mentions in older docs. None carries a value.

## Checks

| Command | Result |
| --- | --- |
| `python3 -m py_compile scripts/*.py` | exit 0 |
| `python3 -m pytest tests -q` | 754 passed, 742 subtests passed |
| `python3 scripts/validate_promoted_export.py` for 2022-2026 | VALIDATION PASSED for each |
| `python3 scripts/validate_rookie_transition_profile.py` (promoted and candidate) | PASSED |
| `python3 scripts/validate_promoted_integrity.py` | PASSED, 32 artifacts across 4 families |
| `python3 scripts/validate_experimental_integrity.py` | PASSED |
| `python3 scripts/build_2024_reconstruction.py --check` | exit 0 |
| `python3 scripts/validate_2023_input_integrity.py` | PASSED |
| `npm run test:runtime-smoke`, `test:card-disclosure`, `test:csv-export` | 1, 39 and 72 passed, 0 failed |
