"""Thin CLI skeleton for the frozen evaluate_run contract."""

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
        description="Validate the frozen evaluate_run CLI contract and report implementation status."
    )
    parser.add_argument("--config", required=True, help="Path to the evaluation config YAML.")
    parser.add_argument("--repo-root", help="Repository root used to resolve canonical default paths.")
    parser.add_argument("--result-table", help="Override the canonical result_table input path.")
    parser.add_argument("--output-dir", help="Override the canonical evaluation output directory.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_root = resolve_repo_root(args.repo_root)
    artifacts = ArtifactPaths.from_repo_root(repo_root)
    config_path = resolve_path(args.config, repo_root / "configs" / "eval" / "default.yaml")
    config, config_sections, config_errors = load_config_snapshot(config_path)

    inputs = {
        "result_table": resolve_path(args.result_table, artifacts.result_table),
    }
    outputs = {
        "output_dir": resolve_path(args.output_dir, artifacts.result_table.parent),
    }

    missing_inputs = collect_missing_inputs(inputs)
    blocking_reasons = config_errors + blocking_reasons_for_missing_inputs(inputs, missing_inputs)
    if blocking_reasons:
        return blocked_contract(
            entrypoint="evaluate_run",
            message="Contract is blocked until evaluation config and result_table input are available.",
            repo_root=repo_root,
            config_path=config_path,
            config_sections=config_sections,
            inputs=inputs,
            outputs=outputs,
            missing_inputs=missing_inputs,
            blocking_reasons=blocking_reasons,
        )

    return pending_implementation(
        entrypoint="evaluate_run",
        message="Contract validated. Thread 6 still owns grouped metric export, case-study generation, and summary writing.",
        repo_root=repo_root,
        config_path=config_path,
        config_sections=config_sections,
        inputs=inputs,
        outputs=outputs,
    )


if __name__ == "__main__":
    raise SystemExit(main())
