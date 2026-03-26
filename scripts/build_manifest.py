"""Thin CLI skeleton for the frozen build_manifest contract."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.contracts import ArtifactPaths
from r34_forecast.utils.thin_cli import (
    blocked_contract,
    blocking_reasons_for_missing_inputs,
    collect_missing_inputs,
    load_config_snapshot,
    pending_implementation,
    resolve_path,
    resolve_repo_root,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate the frozen build_manifest CLI contract and report implementation status."
    )
    parser.add_argument("--config", required=True, help="Path to the data config YAML.")
    parser.add_argument("--repo-root", help="Repository root used to resolve canonical default paths.")
    parser.add_argument("--jtwc", help="Override the canonical JTWC raw-input path.")
    parser.add_argument("--ibtracs", help="Override the canonical IBTrACS raw-input path.")
    parser.add_argument("--output", help="Override the canonical storm_manifest output path.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_root = resolve_repo_root(args.repo_root)
    artifacts = ArtifactPaths.from_repo_root(repo_root)
    config_path = resolve_path(args.config, repo_root / "configs" / "data" / "default.yaml")
    config, config_sections, config_errors = load_config_snapshot(config_path)

    inputs = {
        "jtwc": resolve_path(args.jtwc, repo_root / "data" / "raw" / "jtwc"),
        "ibtracs": resolve_path(args.ibtracs, repo_root / "data" / "raw" / "ibtracs"),
    }
    outputs = {
        "storm_manifest": resolve_path(args.output, artifacts.storm_manifest),
    }

    missing_inputs = collect_missing_inputs(inputs)
    blocking_reasons = config_errors + blocking_reasons_for_missing_inputs(inputs, missing_inputs)
    if blocking_reasons:
        return blocked_contract(
            entrypoint="build_manifest",
            message="Contract is blocked until data config and upstream JTWC/IBTrACS inputs are present.",
            repo_root=repo_root,
            config_path=config_path,
            config_sections=config_sections,
            inputs=inputs,
            outputs=outputs,
            missing_inputs=missing_inputs,
            blocking_reasons=blocking_reasons,
        )

    return pending_implementation(
        entrypoint="build_manifest",
        message="Contract validated. Thread 1 still owns the JTWC/IBTrACS parser and manifest writer implementation.",
        repo_root=repo_root,
        config_path=config_path,
        config_sections=config_sections,
        inputs=inputs,
        outputs=outputs,
    )


if __name__ == "__main__":
    raise SystemExit(main())
