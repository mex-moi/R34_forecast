# R34 Forecast

Research scaffold for short-range tropical cyclone `R34` forecasting from multichannel geostationary satellite imagery.

## Project goal

This repository is organized for a Western North Pacific `0-24h` `R34` forecasting project with three parallel tracks:

- data engineering and quality control
- baseline and deep learning experiments
- evaluation, interpretation, and paper writing

## Repository layout

```text
R34_forecast/
  configs/               Experiment and data configs
  data/                  Raw, interim, and processed data roots
  docs/                  Architecture, contracts, runbook, and status docs
  experiments/           Experiment registry and result exports
  notebooks/             EDA and case-study notebooks
  scripts/               Thin CLI contract definitions
  src/r34_forecast/      Python package for data, models, training, and eval
  tests/                 Contract tests and frozen fixtures
```

## Main docs
- [Execution runbook](./docs/llm_execution_runbook.md)
- [Git strategy](./docs/git_strategy.md)
- [Contracts overview](./docs/contracts/README.md)
- [Project architecture](./docs/project_architecture.md)
- [Project status](./docs/project_status/PROJECT_STATUS.md)
- [Task prompt template](./docs/project_status/TASK_PROMPT_TEMPLATE.md)
- [T0 task prompts](./docs/project_status/T0_TASK_PROMPTS.md)
- [Research plan](./r34_forecast_research_plan.md)
- [Data and experiment plan](./r34_forecast_data_experiment_plan.md)
- [Paper writing plan](./r34_forecast_paper_writing_plan.md)
- [Multi-thread collaboration plan](./r34_forecast_multi_thread_collaboration_plan.md)

## Canonical sources of truth

During the pre-coding stabilization round, shared-contract precedence is:

1. Machine-readable code contracts in `src/r34_forecast/data/contracts.py`
2. Contract tests and frozen fixtures in `tests/fixtures/`
3. Human-readable contract docs in `docs/contracts/`
4. Older planning text elsewhere in the repository

The canonical experiment registry format is [experiment_registry.csv](./experiments/experiment_registry.csv).
The Markdown file in the same folder is explanatory only.

## Repository workflow

- `main` is the only long-lived branch.
- Start work from short task branches such as `feat/T4-01-R1-I1-baseline-cli`.
- Rebase onto the latest `main` and keep history linear when merging back.
- Use [experiment_registry.csv](./experiments/experiment_registry.csv) and milestone tags rather than long-lived experiment branches.
- Keep raw data, interim data, processed data, checkpoints, logs, and local caches out of Git history.
- Detailed rules live in [docs/git_strategy.md](./docs/git_strategy.md).
