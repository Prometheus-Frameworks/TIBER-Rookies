# Promoted Export Contract: Rookie Alpha (pre-draft v0)

The promoted export contract is the authoritative producer output of this repository.

## Canonical promoted path + filename contract

All promoted outputs live in:

- `exports/promoted/rookie-alpha/`

For a given `{season}`, filenames are fixed:

- `{season}_rookie_alpha_predraft_v0.json`
- `{season}_rookie_alpha_predraft_v0.csv`
- `{season}_manifest.json`

Example for season `2026`:

- `exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json`
- `exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.csv`
- `exports/promoted/rookie-alpha/2026_manifest.json`

Static rookie prototype routes in this repo may read mapped data derived from these artifacts, but they do not replace this contract as system-of-record output.

## JSON contract

Top-level fields:

- `model`
  - `name`: `tiber-rookie-alpha`
  - `stage`: `pre-draft`
  - `label`: `pre-draft v0`
  - `model_version`: current producer version is `rookie-alpha-predraft-v0.5.0`. The `pre-draft v0` label and promoted filenames identify the artifact family, not the model version.
  - `formula`
    - `ras_weight` (0.35)
    - `production_weight` (0.45)
    - `draft_capital_proxy_weight` (0.20)
    - `age_at_entry_supported` (false in v0)
- `generated_at`: ISO-8601 UTC timestamp
- `run_id`: run identifier shared with manifest
- `season`: integer season (example: `2026`)
- `coverage_summary`
  - `players_total`
  - `players_with_any_missing_input`
  - `players_with_full_inputs`
  - `players_with_context_fields` (additive count of players with deterministic context rows attached)
  - `input_alignment`: pre-scoring alignment diagnostics. Includes `duplicate_rows_skipped`, `identity_conflicts_skipped`, `missing_combine`, `missing_production`, `missing_draft_proxy`, and `total_excluded`. Missing-source counts can overlap; `total_excluded` counts distinct excluded player IDs, including cross-source identity conflicts. `missing_combine` counts IDs without a computed RAS score; those players may still be included through resolved athletic inputs, so this counter does not itself count exclusions.
- `source_files_used`: list of artifact file paths used for the run
- `players`: ordered list, highest `rookie_alpha_0_100` first

Player fields:

- `rookie_alpha_rank`
- `talent_rank`: rank within the promoted cohort by talent_score_0_100 descending; ties broken by player_id ascending
- `draft_proxy_delta`: `talent_rank − rookie_alpha_rank`; positive means the player ranks better under Rookie Alpha than under the talent score, negative means worse, and zero means no ranking movement. This compares the two rankings; it does not isolate the effect of draft capital from other Alpha-specific adjustments.
- `player_id`
- `player_name`
- `position`
- `scores`
  - `ras_0_100`
  - `athletic_score_0_100`: resolved 0–100 athletic input, which can differ from raw RAS.
  - `athletic_source`: label for the athletic input or fallback used.
  - `athletic_confidence`: 0–1 confidence assigned to the athletic input, not a player-outcome probability.
  - `athletic_explainer`: explanation of the athletic input selection.
  - `production_0_100`
  - `age_adjusted_production_0_100`: separate production signal derived from age-related context; `null` when unavailable. It is not a standalone age-at-entry input.
  - `draft_capital_proxy_0_100`: **market investment context only** — normalized from overall NFL draft pick or pre-draft big board rank (all positions). Not suitable as a positional consensus comparison target because overall boards include defenders, OL, and QBs that crowd skill-position slots. Kept as a market-investment signal.
  - `talent_score_0_100`: resolved athletic input and production blended without draft capital proxy (athletic weight 0.4375, production weight 0.5625), clamped to 0–100. The athletic input falls back to raw RAS, then 50.0; missing production defaults to 50.0.
  - `rookie_alpha_0_100`
  - `ceiling_bonus`: positive adjustment from eligible exceptional metrics; `null` when no positive adjustment applies.
  - `market_conviction_ras_override`: qualifying low-RAS adjustment; `null` when not applied.
  - `market_conviction_reason`: explanatory text for that adjustment, or `null`.
  - `wr_translation_penalty`: applied WR translation penalty, or `null`.
  - `wr_translation_signals`: text describing the WR translation signals, or `null`.
  - `consensus_position_rank_blended`: blended positional rank from all available positional consensus sources (integer; `null` when no source data). E.g. `1` = consensus WR1/RB1/etc. for this class.
  - `consensus_position_rank_sources_count`: number of consensus sources contributing to the blended rank (`null` when no data).
  - `consensus_score_positional_0_100`: expected score on the 0-100 alpha scale for a player at their blended positional consensus rank, derived from per-position rank curves. **This is the correct comparison target for model vs. consensus.** `null` when no positional source data.
  - `evidence_completeness_score`: 0–1 completeness measure used to determine the display cap; not a calibrated probability.
  - `consensus_delta_positional_raw`: Rookie Alpha minus positional consensus score, rounded to one decimal before the cap.
  - `consensus_delta_positional_cap_limit`: maximum absolute display delta for the completeness band.
  - `consensus_delta_positional_cap_tier`: label of the completeness band used for the cap.
  - `consensus_delta_positional`: evidence-capped display delta. The cap preserves direction: positive = model more bullish than positional consensus; negative = more bearish. Use the raw field when the uncapped difference is needed. Both deltas and the cap fields are `null` when positional consensus is unavailable.
  - `evidence_tier`: qualitative classification based on evidence and disagreement.
  - `evidence_tier_reason`: why the classification was assigned.
  - `is_capped_disagreement`: `true` when the cap reduces the absolute delta by at least 1 point; `false` when it does not or when positional consensus is unavailable.
  - `market_investment_delta_legacy`: **(deprecated)** formerly `consensus_delta`. `rookie_alpha_0_100 − draft_capital_proxy_0_100`. Structurally misleading for positional interpretation — overall draft capital compresses skill-player slots against defenders and QBs. Retained for backward compatibility only; consumers should migrate to `consensus_delta_positional`.
  - `score_caveats`: optional list of explanatory strings, omitted when there are no caveats.
- `model_inputs_missing`: list of missing components (`athletic`, `production`, `draft_capital_proxy`)
- `exceptional_metrics`: optional list of exceptional metrics from combine or prospect context.
- `context` (optional additive block with deterministic translation/context fields; unavailable values stay `null`)
- `evidence` (optional additive block)
  - `evidence_tags` (fixed vocabulary)
  - `context_flags` (fixed vocabulary)
  - `translation_flags` (fixed surfaced subset for board/detail/compare)
  - `evidence_summary` (template-style deterministic summary) — research/scouting context, **not** a canonical model-input truth surface. Content rules: [`evidence-summary-provenance-policy.md`](evidence-summary-provenance-policy.md).
  - `context_source` (provenance label)

### Semantic distinction: market investment vs. positional consensus

These are two different concepts and must not be conflated:

| Field | What it measures | Basis |
|---|---|---|
| `draft_capital_proxy_0_100` | Market investment / overall board slot | Overall NFL draft pick or big-board rank (all positions) |
| `consensus_score_positional_0_100` | Positional consensus quality expectation | Positional rank (WR1, RB1…) mapped through per-position score curves |
| `consensus_delta_positional_raw` | Uncapped difference from positional consensus | `alpha − consensus_score_positional` |
| `consensus_delta_positional` | Evidence-capped display difference | Raw delta limited by the evidence-completeness band |
| `market_investment_delta_legacy` | (deprecated) alpha vs. overall draft capital | `alpha − draft_capital_proxy` — structurally biased for skill players |

Compatibility notes:

- The completeness cap applies to the displayed disagreement, not the Rookie Alpha score or ranking.
- Consumers may ignore the optional `context` and `evidence` blocks.
- This documents current promoted pre-draft output; it does not revise frozen artifacts or authorize a new downstream integration.

## CSV contract

Columns (27, in emitted order):

1. `rookie_alpha_rank`
2. `player_id`
3. `player_name`
4. `position`
5. `ras_0_100`
6. `athletic_score_0_100`
7. `athletic_source`
8. `production_0_100`
9. `draft_capital_proxy_0_100`
10. `talent_score_0_100`
11. `rookie_alpha_0_100`
12. `consensus_position_rank_blended`
13. `consensus_score_positional_0_100`
14. `evidence_completeness_score`
15. `consensus_delta_positional_raw`
16. `consensus_delta_positional_cap_limit`
17. `consensus_delta_positional_cap_tier`
18. `consensus_delta_positional`
19. `evidence_tier`
20. `evidence_tier_reason`
21. `is_capped_disagreement`
22. `market_investment_delta_legacy` *(deprecated; formerly `consensus_delta`)*
23. `talent_rank`
24. `draft_proxy_delta`
25. `model_inputs_missing`
26. `market_conviction_ras_override`
27. `wr_translation_penalty`

CSV is a flattened companion artifact for row-oriented ingestion.

## Manifest contract (`*_manifest.json`)

Top-level fields:

- `season`
- `model_version`
- `generated_at`
- `run_id`
- `input_files`: list of
  - `path`
  - `sha256`
  - `row_count`
- `coverage_summary`: same object as in the export JSON, including `players_with_context_fields` and `input_alignment`.
- `output_files`: list of
  - `path`
  - `sha256`
- `export_metadata` (must match export metadata exactly)
  - `season`
  - `model_version`
  - `generated_at`
  - `run_id`
  - `coverage_summary`
  - `source_files_used`

## Standard production + validation sequence (2026)

### 2026 temporary pre-draft draft-capital proxy rule

For the real 2026 seed pool, `draft_capital_proxy_0_100` is a temporary pre-draft conversion from seeded `big_board_rank` values. It is explicitly not equivalent to realized NFL draft capital.

Optional deterministic scoring/context artifact:

- `data/processed/2026_prospect_context.json`

Applied deterministic mapping:

- `1–10` => `95`
- `11–20` => `85`
- `21–32` => `75`
- `33–50` => `65`
- `51–75` => `55`
- `76–100` => `45`
- missing or `>100` => `null`

Only entries with a seeded `big_board_rank` are eligible for conversion.

Run from repo root:

```bash
python3 scripts/compute_rookie_alpha.py \
  --season 2026 \
  --combine-input data/raw/2026_combine_results.json \
  --production-input data/processed/2026_college_production.json \
  --draft-proxy-input data/processed/2026_draft_capital_proxy.json \
  --context-input data/processed/2026_prospect_context.json \
  --positional-consensus-input data/processed/2026_positional_consensus.json \
  --output-json exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json \
  --output-csv exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.csv \
  --output-manifest exports/promoted/rookie-alpha/2026_manifest.json

python3 scripts/validate_promoted_export.py \
  --export-json exports/promoted/rookie-alpha/2026_rookie_alpha_predraft_v0.json \
  --manifest exports/promoted/rookie-alpha/2026_manifest.json
```

The `--positional-consensus-input` flag defaults to `data/processed/{season}_positional_consensus.json` when omitted. When the file is absent, blended rank, source count, consensus score, both deltas, and cap limit/tier are `null`. Completeness is still reported, `evidence_tier` is `insufficient_evidence`, and `is_capped_disagreement` is `false`.

### Positional consensus input format

Positional consensus data lives in `data/processed/{season}_positional_consensus.json`. The schema supports multiple sources per class year so blending improves as more boards are ingested:

```json
{
  "class_year": 2026,
  "sources": [
    {
      "source": "source_name",
      "snapshot_date": "YYYY-MM-DD",
      "notes": "Human-readable provenance description",
      "entries": [
        {
          "player_id": "wr-jordyn-tyson",
          "player_name": "Jordyn Tyson",
          "position": "WR",
          "positional_rank": 1,
          "overall_rank": 6
        }
      ]
    }
  ]
}
```

When multiple sources are present, ranks are averaged (mean) and rounded to the nearest integer for `consensus_position_rank_blended`.

Expected validator output:

```text
VALIDATION PASSED
```

## Downstream validation requirements

Consumers should reject an export if any of the following fail:

1. Missing companion files (`.json`, `.csv`, manifest).
2. Input/output hash mismatch against manifest.
3. `export_metadata` mismatch with manifest top-level metadata.
4. Coverage counts outside expected operating thresholds.

For TIBER-Fantasy-specific ingest gates and CLI workflow, see `docs/tiber-fantasy-consumer-contract.md`.
