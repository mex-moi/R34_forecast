# Fixture Inventory

This folder stores the frozen minimal fixtures used by contract tests and prompt grounding.

## jtwc_minimal_raw.txt

- Purpose: synthetic raw best-track snippet for normalization and manifest smoke tests.
- Upstream input: thread 1 JTWC parser work.
- Downstream consumers: manifest contract tests, schema docs, future parser smoke tests.
- Do not infer: raw-file parsing edge cases, alternate delimiters, or missing-field policy beyond the rows shown here.

## jtwc_preamble_tab_raw.txt

- Purpose: minimal raw sample with preamble noise and tab-separated fields for parser detection tests.
- Upstream input: thread 1 JTWC parser work.
- Downstream consumers: parser smoke tests.
- Do not infer: broad support for arbitrary free-form preambles or all tabular JTWC variants beyond this single detection edge.

## jtwc_whitespace_raw.txt

- Purpose: minimal raw sample with whitespace-delimited fields for parser detection tests.
- Upstream input: thread 1 JTWC parser work.
- Downstream consumers: parser smoke tests.
- Do not infer: universal support for every fixed-width or loosely spaced JTWC export beyond this delimiter edge.

## jtwc_missing_r34_nw_raw.txt

- Purpose: minimal raw sample that exercises the missing-required-column error path.
- Upstream input: thread 1 JTWC parser work.
- Downstream consumers: parser smoke tests.
- Do not infer: nullable quadrant semantics or permission to drop required manifest inputs.

## jtwc_unsupported_raw.txt

- Purpose: non-tabular sample that exercises the unsupported-format error path.
- Upstream input: thread 1 JTWC parser work.
- Downstream consumers: parser smoke tests.
- Do not infer: fallback parsing behavior for arbitrary text blobs.

## jtwc_atcf_named_raw.txt

- Purpose: minimal headerless ATCF BEST-track sample with a populated `storm_name` slot and trailing metadata.
- Upstream input: thread 1 real-data JTWC parser recovery work.
- Downstream consumers: parser regression tests for the headerless ATCF reader path.
- Do not infer: support for every ATCF optional tail field beyond preserving the canonical raw columns.

## jtwc_atcf_short_raw.txt

- Purpose: minimal headerless ATCF BEST-track sample that omits the optional `storm_name` slot.
- Upstream input: thread 1 real-data JTWC parser recovery work.
- Downstream consumers: parser regression tests for short ATCF row variants.
- Do not infer: nullable required-column semantics or broad support for every short non-WP ATCF layout.

## jtwc_atcf_invalid_raw.txt

- Purpose: mixed headerless ATCF sample that exercises the fail-fast invalid-row path with line-level error reporting.
- Upstream input: thread 1 real-data JTWC parser recovery work.
- Downstream consumers: parser regression tests for explicit malformed ATCF errors.
- Do not infer: permission to silently skip malformed rows inside a real JTWC file.

## jtwc_atcf_multi_radii_raw.txt

- Purpose: minimal headerless ATCF sample with `34/50/64` multi-radius rows plus a `0`-radius placeholder fallback for parser dedupe tests.
- Upstream input: thread 1 real-data JTWC manifest QC work.
- Downstream consumers: parser regression tests that lock the `34 kt` preference and zero-radius placeholder fallback.
- Do not infer: support for arbitrary ATCF wind-radius products beyond the frozen `34 kt` manifest input semantics.

## ibtracs_minimal.csv

- Purpose: minimal IBTrACS join sample for storm id / season / name cross-check smoke tests.
- Upstream input: thread 1 IBTrACS cross-check work.
- Downstream consumers: thread 1 cross-check regression tests and future manifest builder smoke validation.
- Do not infer: broader IBTrACS schema coverage, multi-row storm history support, or storm-name backfill policy beyond this single match case.

## ibtracs_units_usa_atcf_minimal.csv

- Purpose: minimal file-based IBTrACS sample with a non-data units row, one `USA_ATCF_ID` match row, and one blank-`USA_ATCF_ID` row.
- Upstream input: thread 1 real-data IBTrACS cleanup work.
- Downstream consumers: thread 1 cross-check and manifest builder tests for units-row filtering plus `USA_ATCF_ID`-first matching.
- Do not infer: broader IBTrACS column coverage, row-level fallback to `SID` when `USA_ATCF_ID` is blank, or any storm-name backfill policy.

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

