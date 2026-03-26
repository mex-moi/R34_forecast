# Git Strategy

Purpose: keep `main` stable while allowing fast local research iteration and future upgrade to a stricter PR workflow if the project grows.

## 1. Branch model

- `main` is the only long-lived branch.
- Do not create long-lived `develop`, `release`, or experiment branches.
- Start each task from `main` and keep one branch aligned with one `task_id / round / iteration` plus one primary writable scope.
- Allowed branch prefixes are `feat`, `fix`, `docs`, `refactor`, `chore`, and `spike`.
- Formal task branches use `type/T4-01-R1-I1-topic`.
- Local-only exploration may use `spike/local-<topic>`, but it is never the canonical record of an experiment or artifact.

Examples:

- `feat/T4-01-R1-I1-baseline-cli`
- `fix/T0-05-R2-I3-status-sync`
- `docs/T0-02-R1-I1-runbook`
- `refactor/T3-02-R2-I1-sample-builder`

## 2. Commit and merge rules

- Commit titles follow `type(scope): summary [T4-01 R1 I1]`.
- Keep each commit to one logical change.
- WIP commits may exist on a task branch, but squash or rewrite them into readable history before merging to `main`.
- Rebase onto the latest `main` before merging.
- Keep `main` linear with fast-forward or rebase-style merges; do not preserve incidental merge commits.
- In the current personal-research mode, PRs are optional, but shared-contract changes still require an explicit self-review before merge.

## 3. Shared-contract change control

`PROJECT_STATUS.md` is the operational coordination board, and Git history should map cleanly to its `task_id / round / iteration` workflow.

Treat the following locations as one coordinated change set whenever shared semantics change:

- `src/r34_forecast/data/contracts.py`
- `tests/fixtures/`
- `docs/contracts/`
- `docs/project_status/PROJECT_STATUS.md`

If one of these changes schema meaning, split rules, metrics definitions, CLI contracts, or artifact locations, update the rest in the same iteration before downstream work resumes.

## 4. Data, experiments, and notebooks

Git tracks:

- source code
- configs
- docs
- frozen fixtures
- lightweight example CSV and JSON files
- `experiments/experiment_registry.csv`

Do not commit:

- `data/raw/**`
- `data/interim/**`
- `data/processed/**`
- `experiments/checkpoints/**`
- `experiments/logs/**`
- `experiments/tmp/**`
- local caches, generated packaging metadata, or notebook bulk outputs

Experiment versioning rule:

- Do not use long-lived Git branches as the experiment registry.
- Register each frozen run in `experiments/experiment_registry.csv`.
- Store large weights, parquet files, zarr stores, and imagery outside the Git history; keep only reproducible references and metadata in the repo.

## 5. Tags and milestones

Use milestone tags only. Do not tag every local run.

Examples:

- `bootstrap/v0`
- `contracts/v0`
- `data/storm_manifest-v1`
- `data/sample_index-v1`
- `exp/baseline-persistence-v1`
- `paper/figures-v1`

Create milestone tags when one of these becomes true:

- repository bootstrap and ignore rules are clean
- shared contracts are frozen
- a data artifact is frozen for downstream consumers
- a reproducible baseline run is frozen
- paper figures or result tables are frozen

## 6. Repo-local defaults

This repository is configured locally to prefer the intended workflow:

- Verified Git executable on this machine: `D:\Git\cmd\git.exe` with the install rooted at `D:\Git`
- `pull.rebase = true`
- `merge.ff = only`
- `commit.template = .gitmessage.txt`

If the repository is re-cloned, re-apply them with:

```powershell
git config --local pull.rebase true
git config --local merge.ff only
git config --local commit.template .gitmessage.txt
```

If a PowerShell session has not refreshed `PATH` yet, run the same commands through `& 'D:\Git\cmd\git.exe' ...` or reopen the shell first.
