"""Thin CLI skeleton for the frozen train_main_model contract."""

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
    infer_run_id,
    load_config_snapshot,
    pending_implementation,
    resolve_path,
    resolve_repo_root,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate the frozen train_main_model CLI contract and report implementation status."
    )
    parser.add_argument("--config", required=True, help="Path to the main-model config YAML.")
    parser.add_argument("--repo-root", help="Repository root used to resolve canonical default paths.")
    parser.add_argument("--sample-index", help="Override the canonical sample_index input path.")
    parser.add_argument("--result-table", help="Override the canonical result_table output path.")
    parser.add_argument("--run-id", help="Override the run identifier inferred from config.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    repo_root = resolve_repo_root(args.repo_root)
    artifacts = ArtifactPaths.from_repo_root(repo_root)
    config_path = resolve_path(args.config, repo_root / "configs" / "models" / "dual_scale_temporal.yaml")
    config, config_sections, config_errors = load_config_snapshot(config_path)
    run_id = args.run_id or infer_run_id(config, "main_model_contract")

    inputs = {
        "sample_index": resolve_path(args.sample_index, artifacts.sample_index),
    }
    outputs = {
        "result_table": resolve_path(args.result_table, artifacts.result_table),
    }

    missing_inputs = collect_missing_inputs(inputs)
    blocking_reasons = config_errors + blocking_reasons_for_missing_inputs(inputs, missing_inputs)
    if blocking_reasons:
        return blocked_contract(
            entrypoint="train_main_model",
            message="Contract is blocked until model config and sample_index input are available.",
            repo_root=repo_root,
            config_path=config_path,
            config_sections=config_sections,
            inputs=inputs,
            outputs=outputs,
            missing_inputs=missing_inputs,
            run_id=run_id,
            blocking_reasons=blocking_reasons,
        )

    return pending_implementation(
        entrypoint="train_main_model",
        message="Contract validated. Thread 5 still owns model training integration, checkpointing, and result export.",
        repo_root=repo_root,
        config_path=config_path,
        config_sections=config_sections,
        inputs=inputs,
        outputs=outputs,
        run_id=run_id,
    )


if __name__ == "__main__":
    raise SystemExit(main())
