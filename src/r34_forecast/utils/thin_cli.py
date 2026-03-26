"""Shared helpers for thin CLI entrypoint skeletons."""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from r34_forecast.train.config import load_yaml_config
from r34_forecast.utils.paths import discover_project_paths

CLI_EXIT_BLOCKED = 2
CLI_EXIT_PENDING = 3


@dataclass(frozen=True)
class ContractState:
    """A structured status payload emitted by thin CLI wrappers."""

    entrypoint: str
    status: str
    message: str
    exit_code: int
    repo_root: str
    config_path: str
    config_sections: tuple[str, ...]
    inputs: dict[str, str] = field(default_factory=dict)
    outputs: dict[str, str] = field(default_factory=dict)
    missing_inputs: tuple[str, ...] = ()
    run_id: str | None = None
    blocking_reasons: tuple[str, ...] = ()

    def to_json(self) -> str:
        """Serialize the payload for human-readable CLI output."""

        return json.dumps(asdict(self), indent=2, sort_keys=True)


def emit_state(state: ContractState) -> int:
    """Print a structured CLI status payload and return its exit code."""

    print(state.to_json())
    return state.exit_code


def resolve_repo_root(repo_root: str | None) -> Path:
    """Resolve the repository root for canonical path defaults."""

    if repo_root:
        return Path(repo_root).resolve()
    return discover_project_paths().repo_root.resolve()


def resolve_path(path: str | None, default: Path) -> Path:
    """Resolve an explicit override or fall back to a canonical path."""

    if path:
        return Path(path).resolve()
    return default.resolve()


def load_config_snapshot(config_path: Path) -> tuple[dict[str, Any] | None, tuple[str, ...], tuple[str, ...]]:
    """Load the required config and return any contract-blocking errors."""

    try:
        config = load_yaml_config(config_path)
    except FileNotFoundError:
        return None, (), (f"Config path does not exist: {config_path}",)
    except ModuleNotFoundError as exc:
        return None, (), (str(exc),)
    except OSError as exc:
        return None, (), (f"Could not read config: {config_path} ({exc})",)

    if not isinstance(config, dict):
        return None, (), (f"Config must deserialize to a mapping: {config_path}",)

    return config, tuple(sorted(str(key) for key in config.keys())), ()


def infer_run_id(config: Mapping[str, Any] | None, fallback: str) -> str:
    """Derive a stable run identifier from config or a fallback name."""

    if isinstance(config, Mapping):
        run_section = config.get("run")
        if isinstance(run_section, Mapping):
            experiment_name = run_section.get("experiment_name")
            if isinstance(experiment_name, str) and experiment_name.strip():
                return experiment_name.strip()
    return fallback


def collect_missing_inputs(input_paths: Mapping[str, Path]) -> tuple[str, ...]:
    """Return the logical input names whose paths do not exist."""

    missing = [name for name, path in input_paths.items() if not path.exists()]
    return tuple(sorted(missing))


def blocking_reasons_for_missing_inputs(
    input_paths: Mapping[str, Path],
    missing_inputs: tuple[str, ...],
) -> tuple[str, ...]:
    """Format consistent blocking reasons for missing upstream inputs."""

    return tuple(
        f"Input path does not exist for {name}: {input_paths[name]}"
        for name in missing_inputs
    )


def blocked_contract(
    *,
    entrypoint: str,
    message: str,
    repo_root: Path,
    config_path: Path,
    config_sections: tuple[str, ...],
    inputs: Mapping[str, Path],
    outputs: Mapping[str, Path],
    blocking_reasons: tuple[str, ...],
    missing_inputs: tuple[str, ...] = (),
    run_id: str | None = None,
) -> int:
    """Emit a consistent contract-blocked payload."""

    return emit_state(
        ContractState(
            entrypoint=entrypoint,
            status="blocked_contract",
            message=message,
            exit_code=CLI_EXIT_BLOCKED,
            repo_root=str(repo_root),
            config_path=str(config_path),
            config_sections=config_sections,
            inputs={name: str(path) for name, path in inputs.items()},
            outputs={name: str(path) for name, path in outputs.items()},
            missing_inputs=missing_inputs,
            run_id=run_id,
            blocking_reasons=blocking_reasons,
        )
    )


def pending_implementation(
    *,
    entrypoint: str,
    message: str,
    repo_root: Path,
    config_path: Path,
    config_sections: tuple[str, ...],
    inputs: Mapping[str, Path],
    outputs: Mapping[str, Path],
    run_id: str | None = None,
) -> int:
    """Emit a consistent payload for a validated-but-not-implemented entrypoint."""

    return emit_state(
        ContractState(
            entrypoint=entrypoint,
            status="pending_implementation",
            message=message,
            exit_code=CLI_EXIT_PENDING,
            repo_root=str(repo_root),
            config_path=str(config_path),
            config_sections=config_sections,
            inputs={name: str(path) for name, path in inputs.items()},
            outputs={name: str(path) for name, path in outputs.items()},
            run_id=run_id,
        )
    )
