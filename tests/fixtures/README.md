# Fixture Inventory

This folder stores the frozen minimal fixtures used by contract tests and prompt grounding.

## jtwc_minimal_raw.txt

- Purpose: synthetic raw best-track snippet for normalization and manifest smoke tests.
- Upstream input: thread 1 JTWC parser work.
- Downstream consumers: manifest contract tests, schema docs, future parser smoke tests.
- Do not infer: raw-file parsing edge cases, alternate delimiters, or missing-field policy beyond the rows shown here.

## storm_manifest_v0_expected.csv

- Purpose: canonical expected rows for `storm_manifest_v0`.
- Upstream input: `jtwc_minimal_raw.txt` after header normalization plus project-fixed fields.
- Downstream consumers: manifest contract tests, sample-index fixture generation, schema docs.
- Do not infer: additional optional columns, alternate basin labels, or nullable `r34_mean` semantics.

## sample_index_v0_expected.csv

- Purpose: canonical expected row for `sample_index_v0`.
- Upstream input: `storm_manifest_v0_expected.csv` plus frozen target naming and split rules.
- Downstream consumers: baseline contract tests, dataset wrapper tests, result-table fixture alignment.
- Do not infer: multiple split strategies, alternate target names, or reordered list fields.

## result_table_v0_expected.csv

- Purpose: canonical expected flat export for baseline/model evaluation.
- Upstream input: `sample_index_v0_expected.csv` plus a smoke prediction output.
- Downstream consumers: evaluation contract tests, grouped-metric helpers, experiment review.
- Do not infer: aggregated metric exports, additional grouping columns, or registry semantics.

## image_cube_metadata_example.json

- Purpose: metadata-only example of the future `image_cube` surface.
- Upstream input: planned image-cube builder contract.
- Downstream consumers: runbook, contract docs, prompt grounding for thread 2.
- Do not infer: binary storage layout details, compression policy, or finalized spatial dimensions beyond this example.
