# sample_index_v0

Canonical code symbol: `SAMPLE_INDEX_V0_SCHEMA`
Artifact format: `parquet`
Primary key: `sample_id`
Canonical artifact path: `data/interim/sample_index/sample_index.parquet`

Purpose:

- Freeze the sample-level training and evaluation interface before baseline and model work starts.
- Give threads `4/5/6` one stable batch contract.

Fixture references:

- Upstream manifest rows: `tests/fixtures/storm_manifest_v0_expected.csv`
- Expected artifact rows: `tests/fixtures/sample_index_v0_expected.csv`

Do not infer beyond this contract:

- Target columns must follow the `target_r34_{horizon}h` naming rule.
- `split` is a frozen artifact field, not an informal runtime label.
- `history_r34` and `input_times` are ordered lists; callers must not reorder them.

| name | dtype | nullable | required | description | producer | consumer | derived_from |
| --- | --- | --- | --- | --- | --- | --- | --- |
| sample_id | string | false | true | Stable sample identifier for one forecast start time. | thread_3.sample_builder | threads_4_5_6 |  |
| storm_id | string | false | true | Storm identifier copied from storm_manifest. | thread_3.sample_builder | threads_4_5_6 |  |
| storm_name | string | true | false | Storm name copied from storm_manifest when available. | thread_3.sample_builder | threads_4_6 |  |
| season | int16 | false | true | Storm season used by split checks and reporting. | thread_3.sample_builder | threads_4_5_6 |  |
| basin | string | false | true | Canonical basin identifier copied from storm_manifest. | thread_3.sample_builder | threads_4_5_6 |  |
| split | string | false | true | Dataset split assignment for the sample. | thread_3.sample_builder | threads_4_5_6 |  |
| t0 | datetime64[ns, UTC] | false | true | Forecast start time for the sample. | thread_3.sample_builder | threads_4_5_6 |  |
| input_times | list[string] | false | true | Ordered input frame times used to construct the sample. | thread_3.sample_builder | threads_4_5 |  |
| image_cube_id | string | false | true | Identifier used to resolve the sample against image_cube storage. | thread_3.sample_builder | threads_4_5 |  |
| current_r34 | float32 | false | true | R34 mean at t0 used by persistence-style baselines. | thread_3.sample_builder | threads_4_6 | storm_manifest_v0.r34_mean at t0 |
| history_r34 | list[float32] | false | true | Ordered historical R34 means used by trend baselines and smoke checks. | thread_3.sample_builder | threads_4_6 | storm_manifest_v0.r34_mean over input_times |
| target_r34_0h | float32 | false | true | Target R34 mean at lead 0 h. | thread_3.sample_builder | threads_4_5_6 | storm_manifest_v0.r34_mean at t0 + 0h |
| target_r34_6h | float32 | false | true | Target R34 mean at lead 6 h. | thread_3.sample_builder | threads_4_5_6 | storm_manifest_v0.r34_mean at t0 + 6h |
| target_r34_12h | float32 | false | true | Target R34 mean at lead 12 h. | thread_3.sample_builder | threads_4_5_6 | storm_manifest_v0.r34_mean at t0 + 12h |
| target_r34_18h | float32 | false | true | Target R34 mean at lead 18 h. | thread_3.sample_builder | threads_4_5_6 | storm_manifest_v0.r34_mean at t0 + 18h |
| target_r34_24h | float32 | false | true | Target R34 mean at lead 24 h. | thread_3.sample_builder | threads_4_5_6 | storm_manifest_v0.r34_mean at t0 + 24h |
