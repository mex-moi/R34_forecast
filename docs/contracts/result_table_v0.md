# result_table_v0

Canonical code symbol: `RESULT_TABLE_V0_SCHEMA`
Artifact format: `csv`
Primary key: `run_id`, `sample_id`, `horizon_hours`
Canonical artifact path: `experiments/results/result_table.csv`

Purpose:

- Freeze the minimal flat export used by evaluation, registry review, and paper support.
- Prevent thread `6` from inventing a separate export format after baseline runs begin.

Fixture references:

- Expected artifact rows: `tests/fixtures/result_table_v0_expected.csv`
- Related run registry: `experiments/experiment_registry.csv`

Do not infer beyond this contract:

- This table is for per-sample prediction rows, not for aggregated metrics.
- Grouping columns are optional and may be empty, but the core prediction columns are mandatory.

| name | dtype | nullable | required | description | producer | consumer | derived_from |
| --- | --- | --- | --- | --- | --- | --- | --- |
| run_id | string | false | true | Unique run identifier for the exported result set. | threads_4_5_6 | threads_0_6 |  |
| stage | string | false | true | Run stage such as baseline or model. | threads_4_5_6 | threads_0_6 |  |
| data_version | string | false | true | Input data artifact version used by the run. | threads_4_5_6 | threads_0_6 |  |
| model_name | string | false | true | Human-readable model or baseline identifier. | threads_4_5_6 | threads_0_6 |  |
| config | string | false | true | Config path or config identifier used by the run. | threads_4_5_6 | threads_0_6 |  |
| split | string | false | true | Dataset split for the sample row. | threads_4_5_6 | threads_0_6 |  |
| sample_id | string | false | true | Sample identifier copied from sample_index. | threads_4_5_6 | threads_0_6 |  |
| storm_id | string | false | true | Storm identifier copied from sample_index. | threads_4_5_6 | threads_0_6 |  |
| t0 | datetime64[ns, UTC] | false | true | Forecast start time copied from sample_index. | threads_4_5_6 | threads_0_6 |  |
| horizon_hours | int16 | false | true | Lead time in hours for the prediction row. | threads_4_5_6 | threads_0_6 |  |
| truth_r34 | float32 | false | true | Observed target R34 value. | threads_4_5_6 | threads_0_6 |  |
| pred_r34 | float32 | false | true | Predicted R34 value. | threads_4_5_6 | threads_0_6 |  |
| error_signed | float32 | false | true | Signed prediction error. | threads_4_5_6 | threads_0_6 | pred_r34 - truth_r34 |
| error_abs | float32 | false | true | Absolute prediction error. | threads_4_5_6 | threads_0_6 | abs(error_signed) |
| size_regime | string | true | false | Optional size-regime label for grouped evaluation. | thread_6.eval | threads_0_6 |  |
| trend_regime | string | true | false | Optional trend-regime label for grouped evaluation. | thread_6.eval | threads_0_6 |  |
| day_night | string | true | false | Optional day or night label for grouped evaluation. | thread_6.eval | threads_0_6 |  |
| coast_regime | string | true | false | Optional land proximity label for grouped evaluation. | thread_6.eval | threads_0_6 |  |
