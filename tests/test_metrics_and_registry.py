from __future__ import annotations

import math
import shutil
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.eval.metrics import build_metric_dict, metric_bias, metric_corr, metric_mae, metric_rmse
from r34_forecast.utils.registry import ExperimentRecord, append_experiment_record


class MetricsAndRegistryTest(unittest.TestCase):
    def test_metrics_return_stable_values(self) -> None:
        y_true = pd.Series([75.0, 85.0, 95.0])
        y_pred = pd.Series([70.0, 90.0, 95.0])

        self.assertAlmostEqual(metric_mae(y_true, y_pred), 10.0 / 3.0)
        self.assertAlmostEqual(metric_rmse(y_true, y_pred), math.sqrt(50.0 / 3.0))
        self.assertAlmostEqual(metric_bias(y_true, y_pred), 0.0)
        self.assertAlmostEqual(metric_corr(y_true, y_pred), 0.944911182523068)

        metrics = build_metric_dict(y_true, y_pred)
        self.assertEqual(set(metrics), {"mae", "rmse", "bias", "corr"})

    def test_registry_appends_only_to_csv(self) -> None:
        record = ExperimentRecord(
            run_id="baseline_smoke_v0",
            stage="baseline",
            data_version="sample_index_v0",
            model_name="persistence",
            config="configs/baselines/default.yaml",
            key_result="mae=5.0",
            status="planned",
            notes="smoke run fixture",
        )

        tmp_path = ROOT / "tests" / "_tmp_registry"
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir(parents=True)
        try:
            csv_path = tmp_path / "experiment_registry.csv"
            frame = append_experiment_record(csv_path, record)
            self.assertEqual(len(frame), 1)
            self.assertTrue(csv_path.exists())

            with self.assertRaises(ValueError):
                append_experiment_record(tmp_path / "experiment_registry.md", record)
        finally:
            shutil.rmtree(tmp_path)


if __name__ == "__main__":
    unittest.main()
