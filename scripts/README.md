# Scripts

This directory now contains thin CLI entrypoints around the package code.

The current round freezes CLI contracts and keeps entrypoints thin. `build_manifest.py` now delegates to the package implementation, while the remaining scripts still provide runnable parameter-bridge skeletons.
Scripts must remain thin; business logic belongs in `src/r34_forecast/`.

## Canonical CLI contracts

| Entry point | Primary input | Primary output | Status |
| --- | --- | --- | --- |
| `build_manifest.py` | raw JTWC/IBTrACS inputs + data config | `data/interim/storm_manifest/storm_manifest.parquet` | implemented thin CLI + package builder |
| `build_image_cube.py` | raw Himawari inputs + data config | `data/interim/image_cube/image_cube.zarr` | entrypoint skeleton available |
| `build_sample_index.py` | `storm_manifest_v0` + `image_cube_v0` + data config | `data/interim/sample_index/sample_index.parquet` | entrypoint skeleton available |
| `train_baseline.py` | `sample_index_v0` + baseline config | run outputs + `experiments/results/result_table.csv` | entrypoint skeleton available |
| `train_main_model.py` | `sample_index_v0` + model config | run outputs + checkpoints + `experiments/results/result_table.csv` | entrypoint skeleton available |
| `evaluate_run.py` | `result_table_v0` + eval config | grouped metrics and paper-ready summaries | entrypoint skeleton available |

## Shared CLI rules

- Every script requires `--config PATH`.
- Every script accepts `--repo-root PATH` to resolve canonical default paths from the repository root.
- Task-specific inputs and outputs can be overridden, but omitted paths fall back to the canonical artifact layout under `data/` and `experiments/`.
- Scripts stay thin. `build_manifest.py` now executes the package-level manifest build, while the other entrypoints still stop at config loading plus path-level contract validation.

## Current exit semantics

- `0`: normal argparse help or explicit success paths added by future implementations
- `2`: contract blocked, such as missing config or missing upstream inputs
- `3`: contract validated, but the owning downstream thread still needs to implement the real business logic

## Rules

- Do not add thick business logic to scripts.
- Do not implement `Lightning`, `SLURM`, or main-model training in this stabilization round.
- New task prompts should cite `docs/llm_execution_runbook.md`, the relevant file in `docs/contracts/`, and the relevant frozen fixture in `tests/fixtures/`.

