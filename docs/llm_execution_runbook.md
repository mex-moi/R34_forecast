# LLM Execution Runbook

Purpose: give agents and engineers one stable operational path during the pre-coding stabilization round.

## 1. Current phase

Active phase: `Phase A - infrastructure and contracts`

Active work in this round:

- freeze `storm_manifest_v0`, `sample_index_v0`, and `result_table_v0`
- maintain code contracts, contract docs, and frozen fixtures as one system
- add contract tests, smoke tests, and prompt-grounding rules
- keep thin CLI entrypoint skeletons aligned with the frozen contracts without implementing thick business logic

Inactive future items in this round:

- `Lightning` trainer implementation
- `SLURM` submission tooling
- `dual_scale_temporal.forward()` implementation
- real `image_cube` build pipeline
- baseline/model training loops beyond contract-level scaffolding

## 2. Required read order before starting a task

1. `docs/project_status/PROJECT_STATUS.md`
2. `docs/git_strategy.md`
3. `docs/contracts/README.md`
4. the relevant schema doc in `docs/contracts/`
5. `tests/fixtures/README.md`
6. the concrete fixture files named by the task
7. `docs/project_status/TASK_PROMPT_TEMPLATE.md` or the concrete dispatched prompt

If these sources disagree, stop and route the conflict to thread `0`.

## 3. Writable vs read-only scope

Writable by default when a task explicitly authorizes it:

- `src/`
- `docs/`
- `tests/`
- `configs/`
- `scripts/`
- `experiments/`

Read-only unless the task explicitly says otherwise:

- planning docs outside the task scope
- unrelated modules owned by other active threads
- generated or future-phase interfaces not yet frozen

## 4. Standard commands

Verified local CPU environment on this machine (`2026-03-26`):

- Git root: `D:\Git`
- Verified Git CLI: `D:\Git\cmd\git.exe`
- Conda root: `D:\miniconda`
- Environment prefix: `D:\miniconda\envs\r34_forecast`
- `python --version`: `3.11.15`
- Editable install completed with `python -m pip install -e . --no-deps`
- Import smoke passed for `numpy`, `pandas`, `pyarrow`, `yaml`, `xarray`, `zarr`, `torch`, and `r34_forecast`
- `python -m compileall src tests scripts` passed
- `python -m pytest -q` passed with `12 passed, 12 subtests passed`
- `r34_forecast_gpu` remains a template-only environment on this machine.

Recommended Conda environment install on Windows PowerShell:

```powershell
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision cpuonly -c pytorch -c conda-forge
& 'D:\miniconda\shell\condabin\conda-hook.ps1'
conda activate r34_forecast
python -m pip install -e . --no-deps
```

GPU environment template for a later NVIDIA machine:

```powershell
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast_gpu python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia -c conda-forge
& 'D:\miniconda\shell\condabin\conda-hook.ps1'
conda activate r34_forecast_gpu
python -m pip install -e . --no-deps
```

Manual setup with the Tsinghua mirror:

```powershell
$condarc = Join-Path $env:TEMP "condarc-tuna-r34.yml"
Set-Content -Path $condarc -Value @(
  "channels:",
  "  - pytorch",
  "  - conda-forge",
  "show_channel_urls: true",
  "default_channels:",
  "  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main",
  "  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r",
  "  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/msys2",
  "custom_channels:",
  "  conda-forge: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud",
  "  pytorch: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud",
  "  nvidia: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud"
)

$env:CONDARC = $condarc
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision cpuonly -c pytorch -c conda-forge --solver classic
```

GPU installation with the same mirror configuration:

```powershell
$env:CONDARC = $condarc
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast_gpu python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia -c conda-forge --solver classic
```

Fallback non-Conda bootstrap:

```powershell
python -m pip install -e ".[dev]"
```

Canonical syntax smoke:

```powershell
python -m compileall src tests scripts
```

Canonical test command:

```powershell
python -m pytest -q
```

Canonical Git check on this machine:

```powershell
& 'D:\Git\cmd\git.exe' --version
& 'D:\Git\cmd\git.exe' -C 'D:\project\R34_forecast' status -sb
```

Suggested import smoke inside the activated Conda environment:

```powershell
python -c "import numpy,pandas,pyarrow,yaml,xarray,zarr,torch,r34_forecast"
```

Additional GPU validation on the target machine:

```powershell
python -c "import torch; print(torch.cuda.is_available())"
python -c "import torch; print(torch.version.cuda)"
```

Use `conda create` as the default setup flow. Keep `environment.yml` and `environment.gpu.yml` as reference manifests that mirror the documented package sets. This repository is currently verified against `D:\miniconda`; use the GPU package set only on an NVIDIA machine, and confirm the driver supports `CUDA 12.1` before installation. If the driver does not support `CUDA 12.1`, adjust `pytorch-cuda` to a compatible version before installation.

If `conda` reports `non-default solver backend (libmamba) ... not recognized`, rerun the create command with `--solver classic`.

If a fresh PowerShell session does not resolve `git` yet, reopen the shell or call `& 'D:\Git\cmd\git.exe' ...` directly.

If install or test bootstrap fails because dependencies cannot be downloaded or are missing locally, record the blocker precisely. Do not workaround by changing the contract to match the broken environment.

## 4A. Repository workflow

- Start from `main` and create one short task branch per `task_id / round / iteration`, such as `feat/T4-01-R1-I1-baseline-cli`.
- Keep one branch aligned with one primary writable scope.
- Rebase onto the latest `main` before merging and keep `main` linear.
- Use `experiments/experiment_registry.csv` and milestone tags to record frozen runs; do not use long-lived experiment branches as the registry.
- If shared semantics change, update code contracts, fixtures, docs, and `PROJECT_STATUS.md` in the same iteration.

## 5. Canonical shared-contract rules

Shared-contract precedence is fixed:

1. machine-readable code contract in `src/r34_forecast/data/contracts.py`
2. contract tests and frozen fixtures in `tests/fixtures/`
3. human-readable dictionaries in `docs/contracts/`
4. older planning text elsewhere in the repo

The canonical experiment registry format is `experiments/experiment_registry.csv`.
`experiments/experiment_registry.md` is explanatory only.

## 6. Stop and escalate rules

Stop at the contract boundary and return control to thread `0` if a task discovers drift in any of these areas:

- schema
- split rules
- metrics definitions
- CLI contract
- artifact path

Minimum drift record:

- `change type`
- `what conflicted`
- `decision` or unresolved question
- `affected threads`
- `required follow-up`
- `resume condition`

Affected downstream tasks may resume only after thread `0` confirms code, tests, fixtures, status, and prompts are aligned again.

## 7. Do-not-infer rules

If the repository does not define one of the following, do not invent it locally:

- new schema fields
- alternate split strategies
- alternate metric names or formulas
- alternate artifact locations
- alternate CLI names or outputs
- future-stage training architecture details

When in doubt, record the blocker and hand back to thread `0`.

## 8. Prompt-grounding rules

Every new task prompt that touches a shared contract must cite:

- `docs/llm_execution_runbook.md`
- at least one relevant schema file in `docs/contracts/`
- at least one relevant fixture in `tests/fixtures/`
- the drift rules in `docs/project_status/PROJECT_STATUS.md`

A prompt is not considered ready for execution until these references are present.
