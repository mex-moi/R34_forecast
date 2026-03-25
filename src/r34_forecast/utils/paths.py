"""Path discovery helpers for the project workspace."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from r34_forecast.data.contracts import ArtifactPaths


@dataclass(frozen=True)
class ProjectPaths:
    repo_root: Path
    configs: Path
    data: Path
    docs: Path
    experiments: Path
    notebooks: Path
    artifacts: ArtifactPaths


def discover_project_paths() -> ProjectPaths:
    """Infer the repository layout from the installed package location."""

    repo_root = Path(__file__).resolve().parents[3]
    return ProjectPaths(
        repo_root=repo_root,
        configs=repo_root / "configs",
        data=repo_root / "data",
        docs=repo_root / "docs",
        experiments=repo_root / "experiments",
        notebooks=repo_root / "notebooks",
        artifacts=ArtifactPaths.from_repo_root(repo_root),
    )
