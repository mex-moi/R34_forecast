# Scripts

This directory is reserved for thin CLI wrappers around the package code.

The current round freezes CLI contracts only. Scripts should remain thin parameter bridges; business logic belongs in `src/r34_forecast/`.

## Canonical CLI contracts

| Entry point | Primary input | Primary output | Status |
| --- | --- | --- | --- |
| `build_manifest.py` | raw JTWC/IBTrACS inputs + data config | `data/interim/storm_manifest/storm_manifest.parquet` | contract frozen, implementation pending |
| `build_image_cube.py` | raw Himawari inputs + data config | `data/interim/image_cube/image_cube.zarr` | contract frozen, implementation pending |
| `build_sample_index.py` | `storm_manifest_v0` + `image_cube_v0` + data config | `data/interim/sample_index/sample_index.parquet` | contract frozen, implementation pending |
| `train_baseline.py` | `sample_index_v0` + baseline config | run outputs + `experiments/results/result_table.csv` | contract frozen, implementation pending |
| `train_main_model.py` | `sample_index_v0` + model config | run outputs + checkpoints + `experiments/results/result_table.csv` | contract frozen, implementation pending |
| `evaluate_run.py` | `result_table_v0` + eval config | grouped metrics and paper-ready summaries | contract frozen, implementation pending |

## Rules

- Do not add thick business logic to scripts.
- Do not implement `Lightning`, `SLURM`, or main-model training in this stabilization round.
- New task prompts should cite `docs/llm_execution_runbook.md`, the relevant file in `docs/contracts/`, and the relevant frozen fixture in `tests/fixtures/`.
