"""Thin CLI entrypoint for building the frozen storm_manifest artifact."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.build_dataset.manifest import (
    build_storm_manifest,
    collect_ibtracs_input_paths,
    collect_jtwc_input_paths,
    summarize_crosscheck_report,
    write_storm_manifest,
)
from r34_forecast.data.contracts import ArtifactPaths
from r34_forecast.utils.thin_cli import (
    blocked_contract,
    blocking_reasons_for_missing_inputs,
    collect_missing_inputs,
    load_config_snapshot,
    resolve_path,
    resolve_repo_root,
)



def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build the frozen storm_manifest artifact while preserving the CLI contract."
    )
    parser.add_argument("--config", required=True, help="Path to the data config YAML.")
    parser.add_argument("--repo-root", help="Repository root used to resolve canonical default paths.")
    parser.add_argument("--jtwc", help="Override the canonical JTWC raw-input path.")
    parser.add_argument("--ibtracs", help="Override the canonical IBTrACS raw-input path.")
    parser.add_argument("--output", help="Override the canonical storm_manifest output path.")
    return parser



def _manifest_input_presence(inputs: dict[str, Path]) -> tuple[tuple[str, ...], tuple[str, ...]]:
    missing_inputs = list(collect_missing_inputs(inputs))
    blocking_reasons = list(blocking_reasons_for_missing_inputs(inputs, tuple(missing_inputs)))

    if "jtwc" not in missing_inputs and not collect_jtwc_input_paths(inputs["jtwc"]):
        missing_inputs.append("jtwc")
        blocking_reasons.append(f"No JTWC raw files were found at: {inputs['jtwc']}")

    if "ibtracs" not in missing_inputs and not collect_ibtracs_input_paths(inputs["ibtracs"]):
        missing_inputs.append("ibtracs")
        blocking_reasons.append(f"No readable IBTrACS files were found at: {inputs['ibtracs']}")

    return tuple(sorted(set(missing_inputs))), tuple(blocking_reasons)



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

    missing_inputs, missing_input_reasons = _manifest_input_presence(inputs)
    blocking_reasons = config_errors + missing_input_reasons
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

    basin = str((config or {}).get("task", {}).get("basin", "western_north_pacific"))
    label_source = str((config or {}).get("labels", {}).get("primary_source", "jtwc"))

    try:
        manifest_frame, crosscheck_report = build_storm_manifest(
            inputs["jtwc"],
            ibtracs_source_path=inputs["ibtracs"],
            basin=basin,
            label_source=label_source,
        )
        output_path = write_storm_manifest(manifest_frame, outputs["storm_manifest"])
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    payload = {
        "config_path": str(config_path),
        "config_sections": config_sections,
        "crosscheck_match_status_counts": summarize_crosscheck_report(crosscheck_report),
        "entrypoint": "build_manifest",
        "inputs": {name: str(path) for name, path in inputs.items()},
        "message": "storm_manifest.parquet written successfully.",
        "outputs": {"storm_manifest": str(output_path)},
        "repo_root": str(repo_root),
        "row_count": int(len(manifest_frame)),
        "status": "success",
    }
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
