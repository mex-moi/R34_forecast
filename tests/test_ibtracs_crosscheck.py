from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from r34_forecast.data.labels.ibtracs import (
    IBTRACS_CROSSCHECK_REPORT_COLUMNS,
    build_ibtracs_crosswalk,
    crosscheck_jtwc_with_ibtracs,
)
from r34_forecast.data.labels.jtwc import coerce_jtwc_canonical_types, parse_best_track_table

FIXTURES = ROOT / "tests" / "fixtures"
IBTRACS_USA_FIXTURE = FIXTURES / "ibtracs_units_usa_atcf_minimal.csv"


def _canonical_jtwc_fixture() -> pd.DataFrame:
    raw_path = FIXTURES / "jtwc_minimal_raw.txt"
    return coerce_jtwc_canonical_types(parse_best_track_table(raw_path), source_path=raw_path)


def _canonical_jtwc_name_sequence(
    names: list[str | None],
    *,
    storm_id: str = "WP012024",
    start_time: str = "2024-08-15T00:00:00Z",
) -> pd.DataFrame:
    start = pd.Timestamp(start_time)
    rows: list[dict[str, object]] = []
    for index, name in enumerate(names):
        rows.append(
            {
                "storm_id": storm_id,
                "storm_name": name if name is not None else "",
                "time": (start + pd.Timedelta(hours=6 * index)).isoformat().replace("+00:00", "Z"),
                "lat": str(18.5 + index * 0.1),
                "lon": str(132.0 - index * 0.1),
                "vmax": str(70 + index),
                "r34_ne": str(90 + index),
                "r34_se": str(80 + index),
                "r34_sw": str(70 + index),
                "r34_nw": str(60 + index),
            }
        )
    return coerce_jtwc_canonical_types(pd.DataFrame(rows))


def test_build_ibtracs_crosswalk_normalizes_join_fields_with_sid_fallback() -> None:
    frame = pd.DataFrame([{" SID ": " wp01 2024 ", " Season ": "2024", " Name ": " Talia "}])
    crosswalk = build_ibtracs_crosswalk(frame)

    assert crosswalk.columns.tolist() == [
        "sid",
        "season",
        "name",
        "usa_atcf_id",
        "sid_norm",
        "usa_atcf_id_norm",
        "match_id_norm",
        "name_norm",
    ]
    assert crosswalk.loc[0, "sid"] == "wp01 2024"
    assert crosswalk.loc[0, "season"] == 2024
    assert crosswalk.loc[0, "name"] == "Talia"
    assert pd.isna(crosswalk.loc[0, "usa_atcf_id"])
    assert crosswalk.loc[0, "sid_norm"] == "WP012024"
    assert pd.isna(crosswalk.loc[0, "usa_atcf_id_norm"])
    assert crosswalk.loc[0, "match_id_norm"] == "WP012024"
    assert crosswalk.loc[0, "name_norm"] == "TALIA"


def test_build_ibtracs_crosswalk_filters_units_row_and_prefers_usa_atcf_id() -> None:
    crosswalk = build_ibtracs_crosswalk(pd.read_csv(IBTRACS_USA_FIXTURE, dtype=str, keep_default_na=False))

    assert len(crosswalk) == 2
    assert crosswalk["season"].tolist() == [2024, 2024]
    assert crosswalk["sid"].tolist() == ["1884177N17124", "1884177N17124"]
    assert crosswalk["match_id_norm"].dropna().tolist() == ["WP012024"]
    assert crosswalk["usa_atcf_id_norm"].dropna().tolist() == ["WP012024"]



def test_build_ibtracs_crosswalk_reports_missing_columns() -> None:
    with pytest.raises(ValueError, match=r"missing_ibtracs_columns:.*season.*name"):
        build_ibtracs_crosswalk(pd.DataFrame({"sid": ["WP012024"]}))


def test_build_ibtracs_crosswalk_prefers_main_track_type_candidates() -> None:
    crosswalk = build_ibtracs_crosswalk(
        pd.DataFrame(
            [
                {
                    "sid": "2022284N15152",
                    "season": 2022,
                    "name": "HAITANG",
                    "usa_atcf_id": "WP242022",
                    "track_type": "main",
                },
                {
                    "sid": "2022287N26154",
                    "season": 2022,
                    "name": "HAITANG",
                    "usa_atcf_id": "WP242022",
                    "track_type": "spur-merge",
                },
            ]
        )
    )

    assert len(crosswalk) == 1
    assert crosswalk.loc[0, "sid"] == "2022284N15152"
    assert crosswalk.loc[0, "match_id_norm"] == "WP242022"


@pytest.mark.parametrize(
    ("ibtracs_rows", "expected_status"),
    [
        ([{"sid": "1884177N17124", "season": 2024, "name": "TALIA", "usa_atcf_id": "WP022024"}], "missing_ibtracs_match"),
        ([{"sid": "1884177N17124", "season": 2023, "name": "TALIA", "usa_atcf_id": "WP012024"}], "season_mismatch"),
        ([{"sid": "1884177N17124", "season": 2024, "name": "TALIAH", "usa_atcf_id": "WP012024"}], "name_mismatch"),
        ([{"sid": "1884177N17124", "season": 2023, "name": "TALIAH", "usa_atcf_id": "WP012024"}], "season_name_mismatch"),
    ],
)
def test_crosscheck_jtwc_with_ibtracs_reports_join_and_mismatch_states(
    ibtracs_rows: list[dict[str, object]],
    expected_status: str,
) -> None:
    report = crosscheck_jtwc_with_ibtracs(_canonical_jtwc_fixture(), pd.DataFrame(ibtracs_rows))
    assert report.loc[0, "match_status"] == expected_status



def test_crosscheck_jtwc_with_ibtracs_uses_usa_atcf_id_when_present() -> None:
    report = crosscheck_jtwc_with_ibtracs(
        _canonical_jtwc_fixture(),
        pd.read_csv(IBTRACS_USA_FIXTURE, dtype=str, keep_default_na=False),
        ibtracs_source_path=IBTRACS_USA_FIXTURE,
    )

    assert report.loc[0, "match_status"] == "matched"
    assert report.loc[0, "season_ibtracs"] == 2024
    assert report.loc[0, "storm_name_ibtracs"] == "Talia"



def test_crosscheck_jtwc_with_ibtracs_reports_missing_usa_atcf_id_candidates() -> None:
    ibtracs = pd.DataFrame(
        [{"sid": "1884177N17124", "season": 2024, "name": "Talia", "usa_atcf_id": ""}]
    )
    report = crosscheck_jtwc_with_ibtracs(_canonical_jtwc_fixture(), ibtracs)

    assert report.loc[0, "match_status"] == "missing_ibtracs_match"
    assert "no USA_ATCF_ID is available for matching" in report.loc[0, "match_detail"]



def test_crosscheck_jtwc_with_ibtracs_reports_ambiguous_match_after_main_filter() -> None:
    ibtracs = pd.DataFrame(
        [
            {
                "sid": "1884177N17124",
                "season": 2024,
                "name": "TALIA",
                "usa_atcf_id": "WP012024",
                "track_type": "main",
            },
            {
                "sid": "1884177N17125",
                "season": 2024,
                "name": "TALIAH",
                "usa_atcf_id": "WP012024",
                "track_type": "main",
            },
            {
                "sid": "1884177N17126",
                "season": 2024,
                "name": "TALIA",
                "usa_atcf_id": "WP012024",
                "track_type": "spur-merge",
            },
        ]
    )
    report = crosscheck_jtwc_with_ibtracs(_canonical_jtwc_fixture(), ibtracs)

    assert report.loc[0, "match_status"] == "ambiguous_ibtracs_match"
    assert "Multiple IBTrACS season/name candidates" in report.loc[0, "match_detail"]



def test_crosscheck_jtwc_with_ibtracs_matches_fixture_chain_without_mutating_input() -> None:
    canonical = _canonical_jtwc_fixture()
    canonical_before = canonical.copy(deep=True)
    ibtracs_path = FIXTURES / "ibtracs_minimal.csv"
    report = crosscheck_jtwc_with_ibtracs(
        canonical,
        pd.read_csv(ibtracs_path),
        jtwc_source_path=FIXTURES / "jtwc_minimal_raw.txt",
        ibtracs_source_path=ibtracs_path,
    )

    assert report.columns.tolist() == list(IBTRACS_CROSSCHECK_REPORT_COLUMNS)
    assert len(report) == 1
    assert report.loc[0, "storm_id"] == "WP012024"
    assert report.loc[0, "season_jtwc"] == 2024
    assert report.loc[0, "season_ibtracs"] == 2024
    assert report.loc[0, "storm_name_jtwc"] == "TALIA"
    assert report.loc[0, "storm_name_ibtracs"] == "Talia"
    assert report.loc[0, "match_status"] == "matched"
    assert_frame_equal(canonical, canonical_before)



def test_crosscheck_jtwc_with_ibtracs_uses_last_non_generic_jtwc_name() -> None:
    canonical = _canonical_jtwc_name_sequence(["INVEST", "ONE", "TALIA"])
    ibtracs = pd.DataFrame(
        [{"sid": "1884177N17124", "season": 2024, "name": "Talia", "usa_atcf_id": "WP012024"}]
    )
    report = crosscheck_jtwc_with_ibtracs(canonical, ibtracs)

    assert report.loc[0, "storm_name_jtwc"] == "TALIA"
    assert report.loc[0, "match_status"] == "matched"



def test_crosscheck_jtwc_with_ibtracs_skips_name_comparison_when_only_generic_names_exist() -> None:
    canonical = _canonical_jtwc_name_sequence(["INVEST", "ONE", "TWO"])
    ibtracs = pd.DataFrame(
        [{"sid": "1884177N17124", "season": 2024, "name": "CompletelyDifferent", "usa_atcf_id": "WP012024"}]
    )
    report = crosscheck_jtwc_with_ibtracs(canonical, ibtracs)

    assert pd.isna(report.loc[0, "storm_name_jtwc"])
    assert report.loc[0, "match_status"] == "matched"



def test_crosscheck_jtwc_with_ibtracs_reports_internal_jtwc_name_conflicts() -> None:
    canonical = _canonical_jtwc_name_sequence(["ASTANI", "ATSANI"], storm_id="WP232020")
    ibtracs = pd.DataFrame(
        [{"sid": "1884177N17124", "season": 2024, "name": "Atsani", "usa_atcf_id": "WP232020"}]
    )
    report = crosscheck_jtwc_with_ibtracs(canonical, ibtracs)

    assert report.loc[0, "match_status"] == "jtwc_name_conflict"
    assert "multiple non-generic names" in report.loc[0, "match_detail"]



def test_crosscheck_jtwc_with_ibtracs_uses_stable_storm_id_year_for_cross_year_storms() -> None:
    canonical = _canonical_jtwc_name_sequence(
        ["INVEST", "BOLAVEN"],
        storm_id="WP012018",
        start_time="2017-12-31T18:00:00Z",
    )
    ibtracs = pd.DataFrame(
        [{"sid": "1884177N17124", "season": 2018, "name": "Bolaven", "usa_atcf_id": "WP012018"}]
    )
    report = crosscheck_jtwc_with_ibtracs(canonical, ibtracs)

    assert report.loc[0, "season_jtwc"] == 2018
    assert report.loc[0, "match_status"] == "matched"

