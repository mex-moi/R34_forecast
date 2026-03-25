# storm_manifest_v0

Canonical code symbol: `STORM_MANIFEST_V0_SCHEMA`
Artifact format: `parquet`
Primary key: `storm_id`, `time`
Canonical artifact path: `data/interim/storm_manifest/storm_manifest.parquet`

Purpose:

- Freeze the canonical storm-level label table before downstream builders start writing data.
- Give threads `2/3/6` one stable field contract.

Fixture references:

- Raw source sample: `tests/fixtures/jtwc_minimal_raw.txt`
- Expected artifact rows: `tests/fixtures/storm_manifest_v0_expected.csv`

Do not infer beyond this contract:

- Missing fields are not implicitly allowed just because older planning text mentioned them.
- `r34_mean` is required in the artifact even if raw upstream files do not provide it directly.

| name | dtype | nullable | required | description | producer | consumer | derived_from |
| --- | --- | --- | --- | --- | --- | --- | --- |
| storm_id | string | false | true | Stable storm identifier used across data sources and downstream artifacts. | thread_1.labels | threads_2_3_6 |  |
| storm_name | string | true | false | Human-readable storm name when provided by the upstream source. | thread_1.labels | threads_3_6 |  |
| time | datetime64[ns, UTC] | false | true | Valid time for the best-track record in UTC. | thread_1.labels | threads_2_3_6 |  |
| season | int16 | false | true | Storm season used by split logic and reporting. | thread_1.labels | threads_3_4_5_6 |  |
| basin | string | false | true | Canonical basin identifier for the project task. | thread_1.labels | threads_2_3_4_5_6 |  |
| lat | float32 | false | true | Storm-center latitude in decimal degrees. | thread_1.labels | threads_2_3_6 |  |
| lon | float32 | false | true | Storm-center longitude in decimal degrees. | thread_1.labels | threads_2_3_6 |  |
| vmax | float32 | false | true | Best-track maximum sustained wind at the valid time. | thread_1.labels | threads_3_5_6 |  |
| r34_ne | float32 | false | true | 34-kt wind radius in the northeast quadrant. | thread_1.labels | threads_3_6 |  |
| r34_se | float32 | false | true | 34-kt wind radius in the southeast quadrant. | thread_1.labels | threads_3_6 |  |
| r34_sw | float32 | false | true | 34-kt wind radius in the southwest quadrant. | thread_1.labels | threads_3_6 |  |
| r34_nw | float32 | false | true | 34-kt wind radius in the northwest quadrant. | thread_1.labels | threads_3_6 |  |
| r34_mean | float32 | false | true | Scalar R34 target defined as the arithmetic mean of the four quadrant radii. | thread_1.labels | threads_3_4_5_6 | mean(r34_ne, r34_se, r34_sw, r34_nw) |
| source | string | false | true | Primary label source used to create the record. | thread_1.labels | threads_3_6 |  |
