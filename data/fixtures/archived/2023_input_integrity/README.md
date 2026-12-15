# Archived 2023 contaminated seed rows

This directory preserves the exact defect-bearing rows identified by
[TIBER-Rookies #285](https://github.com/Prometheus-Frameworks/TIBER-Rookies/issues/285).
They are fixtures of what previously ran, not facts to consume.

The complete seed files stayed byte-for-byte unchanged at their original
paths until 2026-12-15, when the 2022-2025 regrade for
[TIBER-Rookies #317](https://github.com/Prometheus-Frameworks/TIBER-Rookies/issues/317)
removed a no-longer-admitted athletic input from
`data/processed/2023_prospect_context.json`. The archived rows were not touched
by that change, and `source_rebinds` records the earlier and current hashes.
`contaminated_seed_rows_v0.json` copies only the rows implicated by the
five confirmed findings and pins the source commit and file hashes. Candidate
corrections live separately under
`data/candidate/2023_input_integrity/v0.1.0/`.

Do not use these archived rows for scoring, reconstruction, regeneration, or
promotion. Their purpose is correction lineage and regression evidence.
