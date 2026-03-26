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
  docs/                  Architecture, contracts, plans, runbook, and status docs
  experiments/           Experiment registry and result exports
  notebooks/             EDA and case-study notebooks
  scripts/               Thin CLI entrypoint skeletons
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
- [Planning docs index](./docs/plans/README.md)

## Environment setup

The recommended local bootstrap path is `conda create` plus an editable install of this package.

Verified local machine setup on `2026-03-26`:

- Git root: `D:\Git`
- Verified Git CLI: `D:\Git\cmd\git.exe`
- Conda root: `D:\miniconda`
- Verified CPU environment: `D:\miniconda\envs\r34_forecast`
- Verified Python version: `3.11.15`
- Project install mode: editable via `python -m pip install -e . --no-deps`
- Verification status: import smoke passed, `python -m compileall src tests scripts` passed, `python -m pytest -q` passed with `12 passed, 12 subtests passed`
- GPU environment is still a documented template and has not been created on this machine yet.

CPU environment:

```powershell
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision cpuonly -c pytorch -c conda-forge
& 'D:\miniconda\shell\condabin\conda-hook.ps1'
conda activate r34_forecast
python -m pip install -e . --no-deps
```

GPU environment template for a future NVIDIA machine:

```powershell
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast_gpu python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia -c conda-forge
& 'D:\miniconda\shell\condabin\conda-hook.ps1'
conda activate r34_forecast_gpu
python -m pip install -e . --no-deps
```

Manual setup with the Tsinghua mirror:

```powershell
$condarc = Join-Path $env:TEMP "condarc-tuna-r34.yml"
@'
channels:
  - pytorch
  - conda-forge
show_channel_urls: true
default_channels:
  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/main
  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/r
  - https://mirrors.tuna.tsinghua.edu.cn/anaconda/pkgs/msys2
custom_channels:
  conda-forge: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud
  pytorch: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud
  nvidia: https://mirrors.tuna.tsinghua.edu.cn/anaconda/cloud
'@ | Set-Content -Path $condarc

$env:CONDARC = $condarc
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision cpuonly -c pytorch -c conda-forge --solver classic
& 'D:\miniconda\shell\condabin\conda-hook.ps1'
conda activate r34_forecast
python -m pip install -e . --no-deps
```

GPU installation with the same mirror configuration:

```powershell
$env:CONDARC = $condarc
& 'D:\miniconda\Scripts\conda.exe' create -n r34_forecast_gpu python=3.11 pip "numpy>=1.26" "pandas>=2.2" "pyarrow>=15.0" "pyyaml>=6.0" "xarray>=2024.2" "zarr>=2.18" "pytest>=8.0" pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia -c conda-forge --solver classic
& 'D:\miniconda\shell\condabin\conda-hook.ps1'
conda activate r34_forecast_gpu
python -m pip install -e . --no-deps
```

Notes:

- This machine's verified Git install lives at `D:\Git`; if a fresh PowerShell session does not resolve `git` yet, reopen the shell or call `& 'D:\Git\cmd\git.exe' ...` directly.
- `environment.yml` and `environment.gpu.yml` are reference manifests that mirror the package sets documented above.
- The recommended setup flow is now the explicit `conda create` command shown in this section.
- Before using the GPU environment, confirm the target machine's NVIDIA driver supports `CUDA 12.1`; if not, adjust `pytorch-cuda` to a compatible version.
- This repository is currently verified against `D:\miniconda`; adjust the path only if you intentionally move or reinstall Conda elsewhere.
- If `conda` reports `non-default solver backend (libmamba) ... not recognized`, rerun the create command with `--solver classic`.
- If you do not want to use Conda, the fallback bootstrap command remains `python -m pip install -e ".[dev]"`.

Suggested validation after activation:

```powershell
python --version
python -c "import numpy,pandas,pyarrow,yaml,xarray,zarr,torch,r34_forecast"
python -m compileall src tests scripts
python -m pytest -q
```

Additional GPU validation on the target machine:

```powershell
python -c "import torch; print(torch.cuda.is_available())"
python -c "import torch; print(torch.version.cuda)"
```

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
