from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"


def _run_script(script_name: str, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script_name), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class ThinCliContractTest(unittest.TestCase):
    def test_help_exposes_common_arguments(self) -> None:
        for script_name in [
            "build_manifest.py",
            "build_image_cube.py",
            "build_sample_index.py",
            "train_baseline.py",
            "train_main_model.py",
            "evaluate_run.py",
        ]:
            with self.subTest(script=script_name):
                completed = _run_script(script_name, "--help")
                self.assertEqual(completed.returncode, 0)
                self.assertIn("--config", completed.stdout)
                self.assertIn("--repo-root", completed.stdout)

    def test_contract_validated_scripts_return_pending(self) -> None:
        cases = [
            {
                "script": "build_manifest.py",
                "config": ROOT / "configs" / "data" / "default.yaml",
                "args": [
                    "--jtwc",
                    str(FIXTURES / "jtwc_minimal_raw.txt"),
                    "--ibtracs",
                    str(FIXTURES / "jtwc_minimal_raw.txt"),
                    "--output",
                    str(ROOT / "data" / "interim" / "storm_manifest" / "storm_manifest.parquet"),
                ],
                "run_id": None,
            },
            {
                "script": "build_image_cube.py",
                "config": ROOT / "configs" / "data" / "default.yaml",
                "args": [
                    "--manifest",
                    str(FIXTURES / "storm_manifest_v0_expected.csv"),
                    "--raw-root",
                    str(FIXTURES),
                    "--output",
                    str(ROOT / "data" / "interim" / "image_cube" / "image_cube.zarr"),
                ],
                "run_id": None,
            },
            {
                "script": "build_sample_index.py",
                "config": ROOT / "configs" / "data" / "default.yaml",
                "args": [
                    "--manifest",
                    str(FIXTURES / "storm_manifest_v0_expected.csv"),
                    "--image-cube",
                    str(FIXTURES / "image_cube_metadata_example.json"),
                    "--output",
                    str(ROOT / "data" / "interim" / "sample_index" / "sample_index.parquet"),
                ],
                "run_id": None,
            },
            {
                "script": "train_baseline.py",
                "config": ROOT / "configs" / "baselines" / "default.yaml",
                "args": [
                    "--sample-index",
                    str(FIXTURES / "sample_index_v0_expected.csv"),
                    "--result-table",
                    str(ROOT / "experiments" / "results" / "result_table.csv"),
                    "--run-id",
                    "baseline-smoke",
                ],
                "run_id": "baseline-smoke",
            },
            {
                "script": "train_main_model.py",
                "config": ROOT / "configs" / "models" / "dual_scale_temporal.yaml",
                "args": [
                    "--sample-index",
                    str(FIXTURES / "sample_index_v0_expected.csv"),
                    "--result-table",
                    str(ROOT / "experiments" / "results" / "result_table.csv"),
                    "--run-id",
                    "main-model-smoke",
                ],
                "run_id": "main-model-smoke",
            },
            {
                "script": "evaluate_run.py",
                "config": ROOT / "configs" / "eval" / "default.yaml",
                "args": [
                    "--result-table",
                    str(FIXTURES / "result_table_v0_expected.csv"),
                    "--output-dir",
                    str(ROOT / "experiments" / "results"),
                ],
                "run_id": None,
            },
        ]

        for case in cases:
            with self.subTest(script=case["script"]):
                completed = _run_script(case["script"], "--config", str(case["config"]), *case["args"])
                self.assertEqual(completed.returncode, 3, msg=completed.stderr or completed.stdout)
                payload = json.loads(completed.stdout)
                self.assertEqual(payload["status"], "pending_implementation")
                self.assertEqual(payload["entrypoint"], Path(case["script"]).stem)
                self.assertTrue(payload["config_sections"])
                self.assertEqual(payload["run_id"], case["run_id"])

    def test_missing_inputs_return_blocked_contract(self) -> None:
        cases = [
            {
                "script": "build_manifest.py",
                "config": ROOT / "configs" / "data" / "default.yaml",
                "args": [
                    "--jtwc",
                    str(ROOT / "tests" / "fixtures" / "does_not_exist.txt"),
                    "--ibtracs",
                    str(FIXTURES / "jtwc_minimal_raw.txt"),
                ],
                "missing_key": "jtwc",
            },
            {
                "script": "build_image_cube.py",
                "config": ROOT / "configs" / "data" / "default.yaml",
                "args": [
                    "--manifest",
                    str(ROOT / "tests" / "fixtures" / "does_not_exist.csv"),
                    "--raw-root",
                    str(FIXTURES),
                ],
                "missing_key": "manifest",
            },
            {
                "script": "build_sample_index.py",
                "config": ROOT / "configs" / "data" / "default.yaml",
                "args": [
                    "--manifest",
                    str(FIXTURES / "storm_manifest_v0_expected.csv"),
                    "--image-cube",
                    str(ROOT / "tests" / "fixtures" / "does_not_exist.json"),
                ],
                "missing_key": "image_cube",
            },
            {
                "script": "train_baseline.py",
                "config": ROOT / "configs" / "baselines" / "default.yaml",
                "args": [
                    "--sample-index",
                    str(ROOT / "tests" / "fixtures" / "does_not_exist.csv"),
                ],
                "missing_key": "sample_index",
            },
            {
                "script": "train_main_model.py",
                "config": ROOT / "configs" / "models" / "dual_scale_temporal.yaml",
                "args": [
                    "--sample-index",
                    str(ROOT / "tests" / "fixtures" / "does_not_exist.csv"),
                ],
                "missing_key": "sample_index",
            },
            {
                "script": "evaluate_run.py",
                "config": ROOT / "configs" / "eval" / "default.yaml",
                "args": [
                    "--result-table",
                    str(ROOT / "tests" / "fixtures" / "does_not_exist.csv"),
                ],
                "missing_key": "result_table",
            },
        ]

        for case in cases:
            with self.subTest(script=case["script"]):
                completed = _run_script(case["script"], "--config", str(case["config"]), *case["args"])
                self.assertEqual(completed.returncode, 2, msg=completed.stderr or completed.stdout)
                payload = json.loads(completed.stdout)
                self.assertEqual(payload["status"], "blocked_contract")
                self.assertIn(case["missing_key"], payload["missing_inputs"])


if __name__ == "__main__":
    unittest.main()
