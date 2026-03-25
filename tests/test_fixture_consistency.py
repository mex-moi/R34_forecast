from __future__ import annotations

import json
import sys
import unittest
from io import StringIO
from pathlib import Path

import pandas as pd
from pandas.testing import assert_frame_equal

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.build_dataset.manifest import compute_r34_mean, validate_manifest_frame
from r34_forecast.data.build_dataset.sample_index import (
    DEFAULT_TARGET_COLUMN_MAP,
    validate_sample_index_frame,
)
from r34_forecast.data.labels.jtwc import require_jtwc_columns, standardize_jtwc_columns
from r34_forecast.datasets.r34_sequence import SampleIndexDataset
from r34_forecast.eval.grouped import build_grouped_metric_table
from r34_forecast.eval.result_table import validate_result_table_frame

FIXTURES = ROOT / "tests" / "fixtures"


class FixtureConsistencyTest(unittest.TestCase):
    def test_manifest_fixture_matches_normalized_raw_sample(self) -> None:
        raw_text = (FIXTURES / "jtwc_minimal_raw.txt").read_text(encoding="utf-8")
        raw_frame = pd.read_csv(StringIO(raw_text))
        raw_frame = standardize_jtwc_columns(raw_frame)
        require_jtwc_columns(raw_frame)

        manifest_frame = raw_frame.copy()
        manifest_frame["season"] = 2024
        manifest_frame["basin"] = "western_north_pacific"
        manifest_frame["source"] = "jtwc"
        manifest_frame["r34_mean"] = compute_r34_mean(manifest_frame)

        expected = pd.read_csv(FIXTURES / "storm_manifest_v0_expected.csv")
        manifest_frame = manifest_frame.loc[:, expected.columns]
        validate_manifest_frame(expected)
        assert_frame_equal(manifest_frame.reset_index(drop=True), expected, check_dtype=False)

    def test_sample_index_fixture_matches_manifest_contract(self) -> None:
        manifest = pd.read_csv(FIXTURES / "storm_manifest_v0_expected.csv")
        sample_index = pd.read_csv(FIXTURES / "sample_index_v0_expected.csv")
        validate_sample_index_frame(sample_index)

        manifest_by_time = manifest.set_index("time")
        row = sample_index.iloc[0]
        input_times = json.loads(row["input_times"])
        history_r34 = json.loads(row["history_r34"])

        self.assertEqual(row["sample_id"], "WP012024_202408150000")
        self.assertEqual(row["storm_id"], "WP012024")
        self.assertEqual(row["split"], "test")
        self.assertEqual(input_times, ["2024-08-14T18:00:00Z", "2024-08-15T00:00:00Z"])
        self.assertEqual(history_r34, [65.0, 75.0])
        self.assertEqual(row["current_r34"], manifest_by_time.loc[row["t0"], "r34_mean"])

        for horizon, column in DEFAULT_TARGET_COLUMN_MAP.items():
            target_time = (pd.Timestamp(row["t0"]) + pd.Timedelta(hours=horizon)).isoformat().replace("+00:00", "Z")
            self.assertEqual(row[column], manifest_by_time.loc[target_time, "r34_mean"])

        dataset = SampleIndexDataset(sample_index, list(DEFAULT_TARGET_COLUMN_MAP.values()))
        sample = dataset[0]
        self.assertEqual(sample.input_times, input_times)
        self.assertEqual(sample.metadata["history_r34"], history_r34)
        self.assertEqual(sample.targets["target_r34_24h"], 115.0)

    def test_result_table_fixture_is_self_consistent(self) -> None:
        result_table = pd.read_csv(FIXTURES / "result_table_v0_expected.csv")
        validate_result_table_frame(result_table)
        self.assertTrue((result_table["error_signed"] == result_table["pred_r34"] - result_table["truth_r34"]).all())
        self.assertTrue((result_table["error_abs"] == (result_table["pred_r34"] - result_table["truth_r34"]).abs()).all())

        grouped = build_grouped_metric_table(result_table, "truth_r34", "pred_r34", "size_regime")
        self.assertEqual(list(grouped["group"]), ["medium"])
        self.assertEqual(int(grouped.loc[0, "count"]), 2)

    def test_image_cube_metadata_fixture_stays_text_only(self) -> None:
        payload = json.loads((FIXTURES / "image_cube_metadata_example.json").read_text(encoding="utf-8-sig"))
        self.assertEqual(payload["artifact_name"], "image_cube")
        self.assertEqual(payload["storage_format"], "zarr")
        self.assertIn("notes", payload)


if __name__ == "__main__":
    unittest.main()
