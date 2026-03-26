from __future__ import annotations

import sys
from pathlib import Path
from uuid import uuid4

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.build_dataset.manifest import (
    MANIFEST_COLUMN_ORDER,
    build_storm_manifest,
    summarize_crosscheck_report,
    validate_manifest_frame,
    write_storm_manifest,
)

FIXTURES = ROOT / "tests" / "fixtures"
IBTRACS_USA_FIXTURE = FIXTURES / "ibtracs_units_usa_atcf_minimal.csv"
TMP_ROOT = ROOT / "experiments" / "tmp"
REAL_JTWC_ROOT = ROOT / "data" / "raw" / "jtwc"
REAL_IBTRACS_ROOT = ROOT / "data" / "raw" / "ibtracs"
NUMERIC_COLUMNS = ["lat", "lon", "vmax", "r34_ne", "r34_se", "r34_sw", "r34_nw", "r34_mean"]
ACCEPTED_REAL_DATA_MATCH_STATUSES = {"matched", "missing_ibtracs_match", "jtwc_name_conflict", "name_mismatch"}


def _expected_manifest_fixture() -> pd.DataFrame:
    expected = pd.read_csv(FIXTURES / "storm_manifest_v0_expected.csv")
    expected["time"] = pd.to_datetime(expected["time"], utc=True).astype("datetime64[ns, UTC]")
    expected["season"] = expected["season"].astype("int16")
    for column in NUMERIC_COLUMNS:
        expected[column] = expected[column].astype("float32")
    return expected.loc[:, list(MANIFEST_COLUMN_ORDER)]



def _require_real_manifest_inputs() -> tuple[Path, Path]:
    if not REAL_JTWC_ROOT.exists() or not any(REAL_JTWC_ROOT.glob("*.dat")):
        pytest.skip(f"real JTWC manifest smoke requires local files under {REAL_JTWC_ROOT}")
    if not REAL_IBTRACS_ROOT.exists() or not any(REAL_IBTRACS_ROOT.rglob("*.csv")):
        pytest.skip(f"real IBTrACS manifest smoke requires local files under {REAL_IBTRACS_ROOT}")
    return REAL_JTWC_ROOT, REAL_IBTRACS_ROOT



def test_build_storm_manifest_matches_expected_fixture_and_crosscheck_report() -> None:
    manifest, crosscheck_report = build_storm_manifest(
        FIXTURES / "jtwc_minimal_raw.txt",
        ibtracs_source_path=IBTRACS_USA_FIXTURE,
        basin="western_north_pacific",
        label_source="jtwc",
    )

    expected = _expected_manifest_fixture()

    assert manifest.columns.tolist() == list(MANIFEST_COLUMN_ORDER)
    assert_frame_equal(manifest.reset_index(drop=True), expected.reset_index(drop=True), check_dtype=True)
    assert summarize_crosscheck_report(crosscheck_report) == {"matched": 1}



def test_write_storm_manifest_writes_schema_valid_parquet() -> None:
    manifest, _ = build_storm_manifest(
        FIXTURES / "jtwc_minimal_raw.txt",
        ibtracs_source_path=IBTRACS_USA_FIXTURE,
        basin="western_north_pacific",
        label_source="jtwc",
    )

    TMP_ROOT.mkdir(parents=True, exist_ok=True)
    output_path = TMP_ROOT / f"manifest-builder-{uuid4().hex}.parquet"
    try:
        written_path = write_storm_manifest(manifest, output_path)
        assert written_path.exists()

        loaded = pd.read_parquet(written_path)
        validate_manifest_frame(loaded)
        assert loaded.columns.tolist() == list(MANIFEST_COLUMN_ORDER)
        assert str(loaded["time"].dtype) == "datetime64[ns, UTC]"
        assert str(loaded["season"].dtype) == "int16"
        for column in NUMERIC_COLUMNS:
            assert str(loaded[column].dtype) == "float32"
        assert_frame_equal(loaded.reset_index(drop=True), manifest.reset_index(drop=True), check_dtype=True)
    finally:
        output_path.unlink(missing_ok=True)



def test_validate_manifest_frame_reports_duplicate_primary_keys() -> None:
    manifest, _ = build_storm_manifest(
        FIXTURES / "jtwc_minimal_raw.txt",
        ibtracs_source_path=IBTRACS_USA_FIXTURE,
        basin="western_north_pacific",
        label_source="jtwc",
    )
    duplicated = pd.concat([manifest, manifest.iloc[[0]]], ignore_index=True)

    with pytest.raises(ValueError, match=r"Manifest primary key is not unique:.*duplicate_key_count=1.*WP012024"):
        validate_manifest_frame(duplicated)



def test_real_data_build_storm_manifest_smoke_reports_expected_crosscheck_states() -> None:
    jtwc_root, ibtracs_root = _require_real_manifest_inputs()
    manifest, crosscheck_report = build_storm_manifest(
        jtwc_root,
        ibtracs_source_path=ibtracs_root,
        basin="western_north_pacific",
        label_source="jtwc",
    )

    validate_manifest_frame(manifest)
    assert not manifest.empty
    assert not crosscheck_report.empty
    assert int(manifest.duplicated(subset=["storm_id", "time"]).sum()) == 0
    assert not manifest.loc[:, [
        "storm_id",
        "time",
        "season",
        "basin",
        "lat",
        "lon",
        "vmax",
        "r34_ne",
        "r34_se",
        "r34_sw",
        "r34_nw",
        "r34_mean",
        "source",
    ]].isna().any().any()

    counts = summarize_crosscheck_report(crosscheck_report)
    assert counts.get("matched", 0) > 0
    assert counts.get("missing_ibtracs_match", 0) > 0
    assert counts.get("jtwc_season_conflict", 0) == 0
    assert counts.get("ambiguous_ibtracs_match", 0) == 0
    assert set(counts).issubset(ACCEPTED_REAL_DATA_MATCH_STATUSES)

    report_by_storm = crosscheck_report.set_index("storm_id")
    assert report_by_storm.loc["WP902024", "match_status"] == "missing_ibtracs_match"
    assert report_by_storm.loc["WP012018", "match_status"] == "matched"
    assert report_by_storm.loc["WP242022", "match_status"] == "matched"
    assert report_by_storm.loc["WP232019", "match_status"] == "name_mismatch"
    assert report_by_storm.loc["WP232020", "match_status"] == "jtwc_name_conflict"

