# Rookie Alpha 2022-2025 regrade on permitted inputs

Date: 2026-12-15
Issue: [TIBER-Rookies #317](https://github.com/Prometheus-Frameworks/TIBER-Rookies/issues/317)
Status: draft for independent review; nothing here is merged or activated in production
Machine-readable change log: [`2026-12-15-rookie-alpha-2022-2025-regrade-changes.json`](2026-12-15-rookie-alpha-2022-2025-regrade-changes.json)

## Summary

Twenty-two promoted 2022-2025 Rookie Alpha grades used SPORQ, a Fantasy Points metric this repository no longer admits (see `AGENTS.md`), as or in their athletic score. Joe approved regrading them on permitted inputs only on December 15, 2026. This change removes every `sporq_percentile` entry from the 2022-2025 prospect context files, regenerates the four promoted exports with the current producer, and rebinds everything that pinned those files.

- 22 grades changed: 19 went down and 3 went up.
- No other player's Alpha, talent or athletic score changed. Other rows changed only in rank, in explainer wording, or both (listed below).
- Woody Marks's restricted metadata was removed. His grade uses RAS, so it stays at 58.4104.
- The 2026 export was not regenerated. Its remaining restricted content is listed under Audit.

The earlier numbers are not republished here, because they were computed with the restricted input. They stay in git at commit `b2a3e6009a7358fd0ff29a46f81b77ab49e23db6` (the head of #319), at the same paths.

## Inputs changed

| File | Change |
| --- | --- |
| `data/processed/2022_prospect_context.json` | Removed 1 `sporq_percentile` entry (Breece Hall) |
| `data/processed/2023_prospect_context.json` | Removed 2 (Bijan Robinson, Jahmyr Gibbs) |
| `data/processed/2024_prospect_context.json` | Removed 3 (Trey Benson, MarShawn Lloyd, Blake Corum) |
| `data/processed/2025_prospect_context.json` | Removed 17 (the 16 regraded 2025 running backs and Woody Marks) |
| `scripts/compute_rookie_alpha.py` | Explainer text only: dropped "(no SPORQ supplement)" and "RAS/SPORQ" from two athletic explainers. Scoring code is unchanged; the producer already ignored SPORQ after #316. |

Each player's `exceptional_metrics` list is left as `[]`. No other field in those files changed, and the files round-trip byte for byte apart from the removed entries.

## Regraded grades

Each grade was recomputed by `python3 scripts/compute_rookie_alpha.py --season <year>` from the files bound in that season's manifest.

| Season | Player | New Alpha | New rank | Athletic source now (was) | Direction |
| --- | --- | ---: | ---: | --- | --- |
| 2022 | Breece Hall | 71.2000 | 4 | RAS (RAS_SPORQ_BLEND) | Down |
| 2023 | Bijan Robinson | 74.5685 | 1 | RAS (RAS_SPORQ_BLEND) | Down |
| 2023 | Jahmyr Gibbs | 73.0224 | 2 | RAS (RAS_SPORQ_BLEND) | Down |
| 2024 | Trey Benson | 67.8852 | 9 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2024 | MarShawn Lloyd | 63.0358 | 12 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2024 | Blake Corum | 53.7203 | 14 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | RJ Harvey | 72.9635 | 7 | RAS (RAS_SPORQ_BLEND) | Down |
| 2025 | Omarion Hampton | 67.7500 | 13 | NEUTRAL_DEFAULT (SPORQ) | Down |
| 2025 | Quinshon Judkins | 66.0820 | 19 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | Kaleb Johnson | 65.1000 | 20 | NEUTRAL_DEFAULT (SPORQ) | Down |
| 2025 | TreVeyon Henderson | 64.2159 | 23 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | DJ Giddens | 63.2095 | 28 | RAS (RAS_SPORQ_BLEND) | Down |
| 2025 | Bhayshul Tuten | 62.6869 | 29 | RAS (RAS_SPORQ_BLEND) | Down |
| 2025 | Tahj Brooks | 61.5841 | 33 | RAS (RAS_SPORQ_BLEND) | Down |
| 2025 | Brashard Smith | 61.3104 | 34 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Up |
| 2025 | Devin Neal | 58.5043 | 37 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | Jordan James | 56.0499 | 41 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Up |
| 2025 | Damien Martinez | 55.6898 | 42 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | Jaydon Blue | 54.8003 | 45 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | Trevor Etienne | 52.2864 | 50 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |
| 2025 | Kyle Monangai | 51.1041 | 55 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Up |
| 2025 | Ollie Gordon II | 50.9237 | 56 | RAS_PARTIAL (RAS_SPORQ_BLEND) | Down |

Fields that changed on these rows: athletic source, score, confidence and explainer; talent score; `market_investment_delta_legacy`; `consensus_delta_positional_raw` (19 rows) and `consensus_delta_positional` (6); `evidence_completeness` (20); `is_capped_disagreement` (2); ranks; and the removed `exceptional_metrics` entry.

Omarion Hampton and Kaleb Johnson have no RAS on file, so the producer's existing missing-input rule gives them the neutral athletic default (50, confidence 0.5). Their grades now rest on production and draft capital only. A permitted athletic source for them would be a separate, sourced change.

## Changes outside the 22

| Kind | Rows | What changed |
| --- | ---: | --- |
| Restricted metadata removed | 1 | Woody Marks (2025): `exceptional_metrics` entry and ranks. Grade unchanged at 58.4104 (RAS). |
| Rank only | 26 | `rookie_alpha_rank`, `talent_rank` and the rank-based `draft_proxy_delta`, because the regraded players moved. |
| Rank and explainer wording | 53 | The same rank fields, plus the reworded athletic explainer text from the producer. |

Each season's manifest changed its `generated_at`, `run_id`, input hashes and output hashes. CSV headers are unchanged. The change log lists every changed row with its changed fields and current values.

## Bindings coordinated with the regenerated exports

- `exports/promoted_integrity_registry_v0.json`: rebuilt with `scripts/validate_promoted_integrity.py --update`. Only the twelve 2022-2025 Alpha files changed.
- 2024 reconstruction: the ledger now pins the regraded producer, 2024 context and 2024 export. The coverage matrix shows the regraded scores for Benson, Lloyd and Corum, each with a regrade note, and the builder still withholds any legacy score whose athletic source is the retired input. Receipt: `data/historical/reconstruction_2024/validation_v2.json`; v0 and v1 stay as recorded.
- 2023 input-integrity bundle (#285): the candidate manifest and archive fixture now pin the current 2023 context and 2023 export files, and each records the earlier hashes under `source_rebinds`. The archived rows and candidate overlays did not change.

## Love and Sadiq

Jeremiyah Love and Kenyon Sadiq are 2026 prospects, and this change does not regenerate the 2026 export. A new test checks that the 2022-2025 manifests bind only their own season's inputs, so no 2026 context, including their unverified entries, can reach these grades.

## Audit of promoted exports

Every file under `exports/promoted/` was searched for restricted field names, source labels and citation text, whether or not they affect a score.

- 2022-2025 Rookie Alpha exports and manifests: clean after this change. A test now guards them.
- 2026 Rookie Alpha predraft export: two grades, Kenyon Sadiq and Eli Stowers, still draw on the restricted metric. That flows into the 2026 post-draft, team and role exports that read the pre-draft Alpha. Context text for Jeremiyah Love, Sadiq and another prospect also cites social posts as its source. Regenerating 2026 changes live cards, so it waits on Joe.
- 2026 transition-profile exports (JSON and CSV): the restricted name appears only as label text in a source name and explainer notes, not as values.
- 2026 predraft explainers still carry the old "(no SPORQ supplement)" wording, which this change removes from the producer; it goes away when 2026 is regenerated.
- `historical_class_comparison.{json,csv}`: stale. Its builder no longer runs on the current CSVs, and nothing reads it. It names no restricted field but may hold values derived from the earlier grades.
- Outside `exports/promoted/`: the 2023 reconstruction outputs still name the metric, and their builder reads a table #316 deleted. UI label handling for a `SPORQ` source is now unreachable.

These items stay open on #317.

## Checks

| Command | Result |
| --- | --- |
| `python3 -m py_compile scripts/compute_rookie_alpha.py` | exit 0 |
| `python3 -m pytest tests -q` | 748 passed, 704 subtests passed |
| `python3 scripts/validate_promoted_export.py` for 2022, 2023, 2024, 2025 and 2026 | VALIDATION PASSED for each |
| `python3 scripts/validate_promoted_integrity.py` | PASSED, 32 artifacts across 4 families |
| `python3 scripts/validate_experimental_integrity.py` | PASSED |
| `python3 scripts/build_2024_reconstruction.py --check` | exit 0 |
| `python3 scripts/validate_2023_input_integrity.py` | PASSED |
| `npm run test:runtime-smoke`, `test:card-disclosure`, `test:csv-export` | 1, 39 and 72 passed, 0 failed |
