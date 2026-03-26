from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.labels.jtwc import (
    JTWC_REQUIRED_COLUMNS,
    coerce_jtwc_canonical_types,
    parse_best_track_table,
    require_jtwc_columns,
    standardize_jtwc_columns,
)

FIXTURES = ROOT / "tests" / "fixtures"
NUMERIC_COLUMNS = ["lat", "lon", "vmax", "r34_ne", "r34_se", "r34_sw", "r34_nw"]
RAW_COMPARISON_COLUMNS = ["storm_id", "storm_name", "time", *NUMERIC_COLUMNS]
ATCF_NAMED_FIXTURE = FIXTURES / "jtwc_atcf_named_raw.txt"
ATCF_SHORT_FIXTURE = FIXTURES / "jtwc_atcf_short_raw.txt"
ATCF_INVALID_FIXTURE = FIXTURES / "jtwc_atcf_invalid_raw.txt"
ATCF_MULTI_RADII_FIXTURE = FIXTURES / "jtwc_atcf_multi_radii_raw.txt"
REAL_DATA_JTWC_DIR = ROOT / "data" / "raw" / "jtwc"
REAL_DATA_STORM_ID_PATTERN = re.compile(r"^b(?P<basin>[a-z]{2})(?P<number>\d{2})(?P<year>\d{4})$", re.IGNORECASE)


def _minimal_jtwc_frame(**overrides: object) -> pd.DataFrame:
    row = {
        "storm_id": "WP012024",
        "storm_name": "TALIA",
        "time": "2024-08-15T00:00:00Z",
        "lat": "18.5",
        "lon": "132.0",
        "vmax": "70",
        "r34_ne": "90",
        "r34_se": "80",
        "r34_sw": "70",
        "r34_nw": "60",
    }
    row.update(overrides)
    return pd.DataFrame([row])


def _real_jtwc_paths() -> list[Path]:
    return sorted(REAL_DATA_JTWC_DIR.glob("*.dat")) if REAL_DATA_JTWC_DIR.exists() else []


def _require_real_jtwc_paths() -> list[Path]:
    paths = _real_jtwc_paths()
    if not paths:
        pytest.skip(f"real JTWC smoke requires local .dat files under {REAL_DATA_JTWC_DIR}")
    return paths


def _require_real_jtwc_file(filename: str) -> Path:
    path = REAL_DATA_JTWC_DIR / filename
    if not path.exists():
        pytest.skip(f"real JTWC regression requires local file: {path}")
    return path


def _expected_stable_storm_id(path: Path) -> str:
    match = REAL_DATA_STORM_ID_PATTERN.fullmatch(path.stem)
    assert match is not None, f"unexpected JTWC raw filename shape: {path}"
    return f"{match.group('basin').upper()}{match.group('number')}{match.group('year')}"


def _parse_real_jtwc_file(path: Path) -> pd.DataFrame:
    parsed = parse_best_track_table(path)
    require_jtwc_columns(parsed)
    return coerce_jtwc_canonical_types(parsed, source_path=path)


def _assert_canonical_real_jtwc_frame(frame: pd.DataFrame, *, source_path: Path) -> None:
    assert not frame.empty, f"expected non-empty canonical frame for {source_path}"
    missing = [column for column in JTWC_REQUIRED_COLUMNS if column not in frame.columns]
    assert not missing, f"expected canonical JTWC columns for {source_path}, missing={missing}"
    assert str(frame["time"].dtype) == "datetime64[ns, UTC]", f"unexpected time dtype for {source_path}"
    for column in NUMERIC_COLUMNS:
        assert str(frame[column].dtype) == "float32", f"unexpected dtype for {source_path}: {column}={frame[column].dtype}"
    assert not frame.loc[:, list(JTWC_REQUIRED_COLUMNS)].isna().any().any(), (
        f"required JTWC values should not be null for {source_path}"
    )
    duplicate_count = int(frame.duplicated(subset=["storm_id", "time"]).sum())
    assert duplicate_count == 0, f"expected unique storm_id/time pairs for {source_path}, duplicate_count={duplicate_count}"
    expected_storm_id = _expected_stable_storm_id(source_path)
    assert frame["storm_id"].eq(expected_storm_id).all(), (
        f"stable storm_id mismatch for {source_path}: expected={expected_storm_id}, "
        f"observed={sorted(frame['storm_id'].unique().tolist())}"
    )


def test_parse_best_track_table_reads_minimal_fixture() -> None:
    parsed = parse_best_track_table(FIXTURES / "jtwc_minimal_raw.txt")
    expected = pd.read_csv(FIXTURES / "jtwc_minimal_raw.txt", dtype=str, keep_default_na=False)
    expected = standardize_jtwc_columns(expected)
    expected = expected.loc[:, parsed.columns]

    require_jtwc_columns(parsed)
    assert parsed.columns.tolist() == RAW_COMPARISON_COLUMNS
    assert_frame_equal(parsed.reset_index(drop=True), expected.reset_index(drop=True), check_dtype=False)


def test_parse_best_track_table_skips_preamble_and_detects_tab_delimiter() -> None:
    raw_path = FIXTURES / "jtwc_preamble_tab_raw.txt"
    parsed = parse_best_track_table(raw_path)
    canonical = coerce_jtwc_canonical_types(parsed, source_path=raw_path)

    assert len(parsed) == 1
    assert parsed.columns.tolist() == RAW_COMPARISON_COLUMNS
    assert canonical.loc[0, "storm_id"] == "WP012024"
    assert canonical.loc[0, "storm_name"] == "TALIA"


def test_parse_best_track_table_detects_whitespace_delimiter() -> None:
    raw_path = FIXTURES / "jtwc_whitespace_raw.txt"
    parsed = parse_best_track_table(raw_path)
    canonical = coerce_jtwc_canonical_types(parsed, source_path=raw_path)

    assert len(parsed) == 1
    assert parsed.columns.tolist() == RAW_COMPARISON_COLUMNS
    assert canonical.loc[0, "storm_id"] == "WP012024"
    assert canonical.loc[0, "lon"] == pytest.approx(132.0)


def test_parse_best_track_table_reads_headerless_atcf_named_fixture() -> None:
    parsed = parse_best_track_table(ATCF_NAMED_FIXTURE)

    require_jtwc_columns(parsed)
    assert parsed.columns.tolist() == RAW_COMPARISON_COLUMNS
    assert len(parsed) == 1
    assert parsed.loc[0, "storm_id"] == "WP012017"
    assert parsed.loc[0, "storm_name"] == "ONE"
    assert parsed.loc[0, "time"] == "2017010718"
    assert parsed.loc[0, "lat"] == "81N"
    assert parsed.loc[0, "lon"] == "1278E"
    assert parsed.loc[0, "r34_nw"] == "0"


def test_parse_best_track_table_reads_headerless_atcf_short_fixture_without_storm_name() -> None:
    parsed = parse_best_track_table(ATCF_SHORT_FIXTURE)

    require_jtwc_columns(parsed)
    assert parsed.columns.tolist() == RAW_COMPARISON_COLUMNS
    assert len(parsed) == 1
    assert parsed.loc[0, "storm_id"] == "WP232021"
    assert parsed.loc[0, "storm_name"] == ""
    assert parsed.loc[0, "time"] == "2021100718"
    assert parsed.loc[0, "vmax"] == "15"
    assert parsed.loc[0, "r34_se"] == "0"


def test_parse_best_track_table_reports_invalid_headerless_atcf_rows() -> None:
    with pytest.raises(ValueError, match=r"unsupported_jtwc_format:.*line=2.*field_count=16"):
        parse_best_track_table(ATCF_INVALID_FIXTURE)


def test_parse_best_track_table_prefers_34kt_rows_and_keeps_zero_placeholder_fallback() -> None:
    parsed = parse_best_track_table(ATCF_MULTI_RADII_FIXTURE)
    canonical = coerce_jtwc_canonical_types(parsed, source_path=ATCF_MULTI_RADII_FIXTURE)

    assert parsed.columns.tolist() == RAW_COMPARISON_COLUMNS
    assert parsed["time"].tolist() == ["2020051312", "2020051318"]
    assert parsed.loc[0, "r34_ne"] == "80"
    assert parsed.loc[0, "r34_se"] == "50"
    assert parsed.loc[0, "r34_sw"] == "50"
    assert parsed.loc[0, "r34_nw"] == "80"
    assert parsed.loc[1, ["r34_ne", "r34_se", "r34_sw", "r34_nw"]].tolist() == ["0", "0", "0", "0"]
    assert int(canonical.duplicated(subset=["storm_id", "time"]).sum()) == 0
    assert canonical.loc[0, "storm_id"] == "WP012020"


def test_standardize_jtwc_columns_trims_and_lowercases_headers() -> None:
    raw = pd.DataFrame(columns=[" STORM_ID ", " Time", "LAT ", "Lon", " VMAX "])
    standardized = standardize_jtwc_columns(raw)
    assert standardized.columns.tolist() == ["storm_id", "time", "lat", "lon", "vmax"]


def test_require_jtwc_columns_reports_missing_columns_directly() -> None:
    frame = pd.DataFrame(columns=["storm_id", "time", "lat", "lon", "vmax"])
    with pytest.raises(ValueError, match=r"missing_jtwc_columns:.*r34_ne.*r34_nw"):
        require_jtwc_columns(frame)


def test_parse_best_track_table_reports_missing_required_columns() -> None:
    with pytest.raises(ValueError, match=r"missing_jtwc_columns:.*r34_nw"):
        parse_best_track_table(FIXTURES / "jtwc_missing_r34_nw_raw.txt")


def test_parse_best_track_table_reports_unsupported_format() -> None:
    with pytest.raises(ValueError, match=r"unsupported_jtwc_format:"):
        parse_best_track_table(FIXTURES / "jtwc_unsupported_raw.txt")


def test_coerce_jtwc_canonical_types_matches_expected_manifest_raw_fields() -> None:
    source_path = FIXTURES / "jtwc_minimal_raw.txt"
    canonical = coerce_jtwc_canonical_types(parse_best_track_table(source_path), source_path=source_path)

    expected = pd.read_csv(FIXTURES / "storm_manifest_v0_expected.csv")
    expected = expected.loc[:, RAW_COMPARISON_COLUMNS].copy()
    expected["time"] = pd.to_datetime(expected["time"], utc=True).astype("datetime64[ns, UTC]")
    for column in NUMERIC_COLUMNS:
        expected[column] = expected[column].astype("float32")

    assert str(canonical["time"].dtype) == "datetime64[ns, UTC]"
    for column in NUMERIC_COLUMNS:
        assert str(canonical[column].dtype) == "float32"

    assert_frame_equal(
        canonical.loc[:, RAW_COMPARISON_COLUMNS].reset_index(drop=True),
        expected.reset_index(drop=True),
        check_dtype=True,
    )


def test_coerce_jtwc_canonical_types_parses_atcf_time_and_coordinates() -> None:
    canonical = coerce_jtwc_canonical_types(
        _minimal_jtwc_frame(time="2017010718", lat="81N", lon="1278E")
    )

    assert canonical.loc[0, "time"] == pd.Timestamp("2017-01-07 18:00:00+00:00")
    assert canonical.loc[0, "lat"] == pytest.approx(8.1)
    assert canonical.loc[0, "lon"] == pytest.approx(127.8)


def test_coerce_jtwc_canonical_types_supports_southern_and_western_atcf_coordinates() -> None:
    canonical = coerce_jtwc_canonical_types(
        _minimal_jtwc_frame(time="2017010718", lat="81S", lon="1278W")
    )

    assert canonical.loc[0, "lat"] == pytest.approx(-8.1)
    assert canonical.loc[0, "lon"] == pytest.approx(-127.8)


def test_coerce_jtwc_canonical_types_stabilizes_storm_id_from_atcf_dat_source_path() -> None:
    frame = pd.DataFrame(
        [
            {
                "storm_id": "WP012017",
                "storm_name": "INVEST",
                "time": "2017123118",
                "lat": "90N",
                "lon": "1301E",
                "vmax": "20",
                "r34_ne": "0",
                "r34_se": "0",
                "r34_sw": "0",
                "r34_nw": "0",
            },
            {
                "storm_id": "WP012018",
                "storm_name": "INVEST",
                "time": "2018010100",
                "lat": "91N",
                "lon": "1289E",
                "vmax": "20",
                "r34_ne": "0",
                "r34_se": "0",
                "r34_sw": "0",
                "r34_nw": "0",
            },
        ]
    )

    canonical = coerce_jtwc_canonical_types(frame, source_path=Path("data/raw/jtwc/bwp012018.dat"))

    assert canonical["storm_id"].tolist() == ["WP012018", "WP012018"]
    assert canonical["time"].tolist() == [
        pd.Timestamp("2017-12-31 18:00:00+00:00"),
        pd.Timestamp("2018-01-01 00:00:00+00:00"),
    ]


def test_coerce_jtwc_canonical_types_normalizes_storm_id_noise() -> None:
    canonical = coerce_jtwc_canonical_types(_minimal_jtwc_frame(storm_id=" wp01 2024 "))
    assert canonical.loc[0, "storm_id"] == "WP012024"


def test_coerce_jtwc_canonical_types_treats_blank_storm_name_as_missing() -> None:
    canonical = coerce_jtwc_canonical_types(_minimal_jtwc_frame(storm_name="   "))
    assert pd.isna(canonical.loc[0, "storm_name"])


def test_coerce_jtwc_canonical_types_reports_blank_storm_id() -> None:
    with pytest.raises(ValueError, match=r"invalid_jtwc_value:.*column=storm_id"):
        coerce_jtwc_canonical_types(_minimal_jtwc_frame(storm_id="   "))


def test_coerce_jtwc_canonical_types_reports_invalid_time() -> None:
    with pytest.raises(ValueError, match=r"invalid_jtwc_value:.*column=time"):
        coerce_jtwc_canonical_types(_minimal_jtwc_frame(time="not-a-timestamp"))


def test_coerce_jtwc_canonical_types_reports_invalid_atcf_coordinate() -> None:
    with pytest.raises(ValueError, match=r"invalid_jtwc_value:.*column=lat"):
        coerce_jtwc_canonical_types(_minimal_jtwc_frame(time="2017010718", lat="81Q"))


def test_coerce_jtwc_canonical_types_reports_invalid_numeric_value() -> None:
    with pytest.raises(ValueError, match=r"invalid_jtwc_value:.*column=vmax"):
        coerce_jtwc_canonical_types(_minimal_jtwc_frame(vmax="bad"))


def test_real_jtwc_named_atcf_file_stays_parseable() -> None:
    path = _require_real_jtwc_file("bwp012017.dat")
    canonical = _parse_real_jtwc_file(path)

    _assert_canonical_real_jtwc_frame(canonical, source_path=path)
    assert canonical["storm_id"].eq("WP012017").all()
    assert canonical["storm_name"].eq("ONE").any()


def test_real_jtwc_short_rows_preserve_missing_and_invest_names() -> None:
    path = _require_real_jtwc_file("bwp232021.dat")
    canonical = _parse_real_jtwc_file(path)

    _assert_canonical_real_jtwc_frame(canonical, source_path=path)
    assert canonical["storm_id"].eq("WP232021").all()
    assert canonical["storm_name"].isna().any()
    assert canonical["storm_name"].dropna().eq("INVEST").any()


def test_real_jtwc_cross_year_file_stabilizes_storm_id_from_source_path() -> None:
    path = _require_real_jtwc_file("bwp012018.dat")
    canonical = _parse_real_jtwc_file(path)

    _assert_canonical_real_jtwc_frame(canonical, source_path=path)
    assert canonical["storm_id"].eq("WP012018").all()
    assert pd.Timestamp("2017-12-31 18:00:00+00:00") in canonical["time"].tolist()


def test_real_jtwc_invest_file_keeps_required_fields_non_null() -> None:
    path = _require_real_jtwc_file("bwp902024.dat")
    canonical = _parse_real_jtwc_file(path)

    _assert_canonical_real_jtwc_frame(canonical, source_path=path)
    assert canonical["storm_id"].eq("WP902024").all()
    assert not canonical.loc[:, list(JTWC_REQUIRED_COLUMNS)].isna().any().any()


def test_real_jtwc_directory_sweep_preserves_canonical_parser_contract() -> None:
    for path in _require_real_jtwc_paths():
        canonical = _parse_real_jtwc_file(path)
        _assert_canonical_real_jtwc_frame(canonical, source_path=path)

