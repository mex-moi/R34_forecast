# Project Architecture

## 1. Architecture goal

This repository is designed to support the full lifecycle of the R34 forecasting project:

- data ingestion and cleaning
- satellite crop generation
- training-sample assembly
- baseline and deep learning experiments
- evaluation, case studies, and paper writing

The layout also mirrors the multi-thread collaboration plan so each thread can own a stable part of the codebase.

## 2. Module map

| Module | Purpose | Main owners |
| --- | --- | --- |
| `src/r34_forecast/data/labels` | Parse and normalize JTWC and IBTrACS storm labels | label thread |
| `src/r34_forecast/data/satellite` | Define Himawari channel metadata and crop helpers | satellite thread |
| `src/r34_forecast/data/build_dataset` | Build `storm_manifest` and `sample_index` artifacts | dataset thread |
| `src/r34_forecast/datasets` | Expose trainable sequence-sample interfaces | dataset and training threads |
| `src/r34_forecast/models/baselines` | Persistence and linear-trend baselines | baseline thread |
| `src/r34_forecast/models/r34_model` | Main dual-scale temporal model contract | model thread |
| `src/r34_forecast/train` | Shared training config and run metadata helpers | baseline and model threads |
| `src/r34_forecast/eval` | Metrics, grouped evaluation, and result formatting | evaluation thread |
| `src/r34_forecast/utils` | Shared paths and experiment registry helpers | coordination thread |
| `docs/contracts` | Human-readable data dictionaries paired with code contracts | coordination thread |
| `docs/llm_execution_runbook.md` | Canonical execution rules for agents and engineers | coordination thread |
| `tests/fixtures` | Frozen examples used by contract and smoke tests | coordination thread |

## 3. Data flow

```text
JTWC / IBTrACS
  -> storm_manifest.parquet

Himawari raw imagery
  -> image_cube.zarr

storm_manifest + image_cube
  -> sample_index.parquet

sample_index
  -> baselines / main model
  -> result_table.csv
  -> grouped evaluation and paper figures
```

## 4. Canonical truth layers

During the stabilization phase, shared-contract precedence is:

1. `src/r34_forecast/data/contracts.py`
2. `tests/fixtures/` and contract tests
3. `docs/contracts/*.md`
4. older planning text and informal notes

Any `schema / split / metrics / CLI / artifact path` conflict must be resolved through thread `0` before downstream work resumes.

## 5. Active and inactive scope

Active in the current round:

- freeze `storm_manifest_v0`, `sample_index_v0`, and `result_table_v0`
- maintain frozen fixtures and contract tests
- define thin CLI contracts and the execution runbook

Explicitly inactive until upstream data and baseline interfaces freeze:

- `Lightning` training framework implementation
- `SLURM` submission tooling
- `dual_scale_temporal.forward()` implementation
- real `image_cube` build pipeline

## 6. Immediate next implementation targets

1. keep contract docs, code schemas, and fixtures in sync
2. complete upstream JTWC parsing against the frozen manifest contract
3. complete sample-index builder against the frozen sample-index contract
4. implement baseline and evaluation entrypoints against frozen CLI contracts
5. update status, runbook, and prompts whenever drift is accepted
