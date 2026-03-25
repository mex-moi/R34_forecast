"""Helpers for loading frozen experiment configs."""

from __future__ import annotations

from pathlib import Path
from typing import Any



def load_yaml_config(path: str | Path) -> dict[str, Any]:
    """Load a YAML config file into a dictionary."""

    try:
        import yaml
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "PyYAML is required to load experiment configs. "
            "Install the project with `python -m pip install -e \".[dev]\"`."
        ) from exc

    with Path(path).open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)
