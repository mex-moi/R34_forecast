"""Helpers for IBTrACS cross-checks and storm ID harmonization."""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

IBTRACS_REQUIRED_COLUMNS = ("sid", "season", "name")
IBTRACS_OPTIONAL_MATCH_COLUMN = "usa_atcf_id"
IBTRACS_CROSSCHECK_REPORT_COLUMNS = (
    "storm_id",
    "season_jtwc",
    "season_ibtracs",
    "storm_name_jtwc",
    "storm_name_ibtracs",
    "match_status",
    "match_detail",
)
_JTWC_GENERIC_SEQUENCE_NAMES = (
    "ONE",
    "TWO",
    "THREE",
    "FOUR",
    "FIVE",
    "SIX",
    "SEVEN",
    "EIGHT",
    "NINE",
    "TEN",
    "ELEVEN",
    "TWELVE",
    "THIRTEEN",
    "FOURTEEN",
    "FIFTEEN",
    "SIXTEEN",
    "SEVENTEEN",
    "EIGHTEEN",
    "NINETEEN",
    "TWENTY",
    "TWENTYONE",
    "TWENTYTWO",
    "TWENTYTHREE",
    "TWENTYFOUR",
    "TWENTYFIVE",
    "TWENTYSIX",
    "TWENTYSEVEN",
    "TWENTYEIGHT",
    "TWENTYNINE",
    "THIRTY",
    "THIRTYONE",
    "THIRTYTWO",
    "THIRTYTHREE",
    "THIRTYFOUR",
    "THIRTYFIVE",
    "THIRTYSIX",
)
_JTWC_GENERIC_SEQUENCE_NAMES_HYPHENATED = (
    "TWENTY-ONE",
    "TWENTY-TWO",
    "TWENTY-THREE",
    "TWENTY-FOUR",
    "TWENTY-FIVE",
    "TWENTY-SIX",
    "TWENTY-SEVEN",
    "TWENTY-EIGHT",
    "TWENTY-NINE",
    "THIRTY-ONE",
    "THIRTY-TWO",
    "THIRTY-THREE",
    "THIRTY-FOUR",
    "THIRTY-FIVE",
    "THIRTY-SIX",
)
_JTWC_GENERIC_STORM_NAMES = frozenset(
    {
        "INVEST",
        *_JTWC_GENERIC_SEQUENCE_NAMES,
        *_JTWC_GENERIC_SEQUENCE_NAMES_HYPHENATED,
        *(name[:10] for name in _JTWC_GENERIC_SEQUENCE_NAMES),
        *(name[:10] for name in _JTWC_GENERIC_SEQUENCE_NAMES_HYPHENATED),
    }
)
_STORM_ID_YEAR_PATTERN = re.compile(r"^[A-Z]{2}\d{2}(?P<year>\d{4})$")


def _format_error(prefix: str, source: str | Path, detail: str) -> str:
    return f"{prefix}: {Path(source)} ({detail})"


def _normalize_columns(frame: pd.DataFrame) -> pd.DataFrame:
    renamed = {column: column.strip().lower() for column in frame.columns}
    return frame.rename(columns=renamed)


def _raise_invalid_value(source: str | Path, column: str, invalid_rows: pd.Series, reason: str) -> None:
    sample_index = invalid_rows.index[0]
    sample_value = invalid_rows.iloc[0]
    raise ValueError(
        _format_error(
            "invalid_ibtracs_value",
            source,
            f"column={column}, row={sample_index}, value={sample_value!r}, reason={reason}",
        )
    )


def _normalize_storm_name(value: object) -> str | None:
    if pd.isna(value):
        return None

    text = str(value).strip()
    if not text:
        return None

    return " ".join(text.upper().split())


def _strip_optional_text(value: object) -> str | pd.NA:
    if pd.isna(value):
        return pd.NA

    text = str(value).strip()
    if not text:
        return pd.NA

    return text


def normalize_storm_id(value: str) -> str:
    """Create a stable storm identifier for joins across sources."""

    return str(value).strip().upper().replace(" ", "")


def storm_year_from_id(value: str) -> int:
    normalized = normalize_storm_id(value)
    match = _STORM_ID_YEAR_PATTERN.fullmatch(normalized)
    if match is None:
        raise ValueError("expected basin/number/year storm_id format")
    return int(match.group("year"))


def season_from_storm_id_series(
    values: pd.Series,
    *,
    source_path: str | Path = "<dataframe>",
    error_prefix: str = "invalid_storm_id",
) -> pd.Series:
    seasons: list[int] = []
    indexes: list[object] = []
    for index, value in values.items():
        indexes.append(index)
        try:
            seasons.append(storm_year_from_id(str(value)))
        except ValueError as exc:
            raise ValueError(
                _format_error(
                    error_prefix,
                    source_path,
                    f"column=storm_id, row={index}, value={value!r}, reason={exc}",
                )
            ) from exc

    return pd.Series(seasons, index=indexes, dtype="int16")


def _normalize_optional_storm_id(value: object) -> str | pd.NA:
    normalized = _strip_optional_text(value)
    if pd.isna(normalized):
        return pd.NA
    return normalize_storm_id(str(normalized))


def _is_generic_jtwc_storm_name(name: str | None) -> bool:
    return bool(name) and name in _JTWC_GENERIC_STORM_NAMES


def _select_jtwc_final_name_candidates(values: pd.Series) -> list[str]:
    candidates: list[str] = []
    for value in values:
        normalized = _normalize_storm_name(value)
        if normalized is None or _is_generic_jtwc_storm_name(normalized):
            continue
        if not candidates or candidates[-1] != normalized:
            candidates.append(normalized)
    return candidates


def build_ibtracs_crosswalk(
    frame: pd.DataFrame,
    *,
    source_path: str | Path = "<dataframe>",
) -> pd.DataFrame:
    """Return a minimal crosswalk table for storm IDs, seasons, and names."""

    result = _normalize_columns(frame.copy())
    source_has_usa_atcf_column = IBTRACS_OPTIONAL_MATCH_COLUMN in result.columns
    source_has_track_type_column = "track_type" in result.columns
    missing = [column for column in IBTRACS_REQUIRED_COLUMNS if column not in result.columns]
    if missing:
        raise ValueError(f"missing_ibtracs_columns: required columns are missing from the IBTrACS table: {missing}")

    if not source_has_usa_atcf_column:
        result[IBTRACS_OPTIONAL_MATCH_COLUMN] = pd.NA

    working_columns = [*IBTRACS_REQUIRED_COLUMNS, IBTRACS_OPTIONAL_MATCH_COLUMN]
    if source_has_track_type_column:
        working_columns.append("track_type")
    result = result.loc[:, working_columns].copy()

    season_values = pd.to_numeric(result["season"], errors="coerce")
    result = result.loc[season_values.notna()].copy()
    season_values = season_values.loc[result.index]
    if result.empty:
        raise ValueError(
            _format_error(
                "invalid_ibtracs_value",
                source_path,
                "no usable data rows remained after filtering non-data season entries",
            )
        )

    invalid_season = season_values % 1 != 0
    if invalid_season.any():
        _raise_invalid_value(source_path, "season", result.loc[invalid_season, "season"], "expected an integer season")
    result["season"] = season_values.astype("int16")

    sid = result["sid"].astype(str).str.strip()
    if (sid == "").any():
        _raise_invalid_value(source_path, "sid", result.loc[sid == "", "sid"], "blank storm identifier")
    result["sid"] = sid
    result["sid_norm"] = sid.map(normalize_storm_id)

    result["name"] = result["name"].map(_strip_optional_text)
    result["name_norm"] = result["name"].map(_normalize_storm_name)

    result[IBTRACS_OPTIONAL_MATCH_COLUMN] = result[IBTRACS_OPTIONAL_MATCH_COLUMN].map(_strip_optional_text)
    result["usa_atcf_id_norm"] = result[IBTRACS_OPTIONAL_MATCH_COLUMN].map(_normalize_optional_storm_id)
    if source_has_usa_atcf_column:
        result["match_id_norm"] = result["usa_atcf_id_norm"]
    else:
        result["match_id_norm"] = result["sid_norm"]

    if source_has_track_type_column:
        track_type = result["track_type"].fillna("").astype(str).str.strip().str.lower()
        result["track_type_norm"] = track_type.mask(track_type == "")
        preferred_match_ids = result.loc[
            result["match_id_norm"].notna() & result["track_type_norm"].eq("main"),
            "match_id_norm",
        ].drop_duplicates()
        if not preferred_match_ids.empty:
            result = result.loc[
                ~result["match_id_norm"].isin(preferred_match_ids) | result["track_type_norm"].eq("main")
            ].copy()

    result = result.loc[
        :,
        [
            "sid",
            "season",
            "name",
            IBTRACS_OPTIONAL_MATCH_COLUMN,
            "sid_norm",
            "usa_atcf_id_norm",
            "match_id_norm",
            "name_norm",
        ],
    ].copy()
    result = result.drop_duplicates().sort_values(
        ["match_id_norm", "sid_norm", "season", "name_norm"],
        na_position="last",
    ).reset_index(drop=True)
    result.attrs["uses_usa_atcf_match"] = source_has_usa_atcf_column
    return result


def _build_jtwc_storm_summary(
    frame: pd.DataFrame,
    *,
    source_path: str | Path = "<dataframe>",
) -> pd.DataFrame:
    result = _normalize_columns(frame.copy())
    missing = [column for column in ("storm_id", "time") if column not in result.columns]
    if missing:
        raise ValueError(
            f"missing_jtwc_crosscheck_columns: required columns are missing from the JTWC table: {missing}"
        )

    if "storm_name" not in result.columns:
        result["storm_name"] = pd.NA

    result["storm_id"] = result["storm_id"].map(normalize_storm_id)

    time_values = pd.to_datetime(result["time"], errors="coerce", utc=True)
    if time_values.isna().any():
        invalid_index = time_values[time_values.isna()].index[0]
        invalid_value = result.loc[invalid_index, "time"]
        raise ValueError(
            _format_error(
                "invalid_jtwc_crosscheck_value",
                source_path,
                f"column=time, row={invalid_index}, value={invalid_value!r}, reason=expected a UTC-compatible timestamp",
            )
        )

    result["_time_utc"] = time_values
    result["_season_jtwc"] = season_from_storm_id_series(
        result["storm_id"],
        source_path=source_path,
        error_prefix="invalid_jtwc_crosscheck_value",
    )
    result["_storm_name_jtwc"] = result["storm_name"].map(_strip_optional_text)
    result = result.sort_values(["storm_id", "_time_utc"]).reset_index(drop=True)

    summaries: list[dict[str, object]] = []
    for storm_id, group in result.groupby("storm_id", sort=True):
        seasons = sorted(int(value) for value in group["_season_jtwc"].dropna().unique().tolist())
        season_conflict = len(seasons) > 1

        final_name_candidates = _select_jtwc_final_name_candidates(group["_storm_name_jtwc"])
        name_conflict = len(set(final_name_candidates)) > 1
        selected_name = final_name_candidates[-1] if final_name_candidates and not name_conflict else pd.NA
        selected_name_norm = final_name_candidates[-1] if final_name_candidates and not name_conflict else None

        summaries.append(
            {
                "storm_id": storm_id,
                "season_jtwc": seasons[0] if len(seasons) == 1 else pd.NA,
                "storm_name_jtwc": selected_name,
                "_storm_name_norm_jtwc": selected_name_norm,
                "_season_conflict_jtwc": season_conflict,
                "_name_conflict_jtwc": name_conflict,
                "_season_candidates_jtwc": seasons,
                "_storm_name_candidates_jtwc": final_name_candidates,
            }
        )

    return pd.DataFrame(summaries)


def _build_missing_ibtracs_match_detail(
    storm: dict[str, object],
    crosswalk: pd.DataFrame,
    *,
    uses_usa_atcf_match: bool,
) -> str:
    if not uses_usa_atcf_match:
        return "No IBTrACS match found for the JTWC storm identifier."

    storm_name_norm = storm.get("_storm_name_norm_jtwc")
    season_jtwc = storm.get("season_jtwc")
    if storm_name_norm is not None and not pd.isna(season_jtwc):
        season_name_candidates = crosswalk.loc[
            (crosswalk["season"] == int(season_jtwc)) & (crosswalk["name_norm"] == storm_name_norm)
        ]
        if not season_name_candidates.empty and season_name_candidates["usa_atcf_id_norm"].isna().all():
            return "IBTrACS has season/name candidates for this storm, but no USA_ATCF_ID is available for matching."

    return "No IBTrACS USA_ATCF_ID match found for the JTWC storm identifier."


def crosscheck_jtwc_with_ibtracs(
    jtwc_frame: pd.DataFrame,
    ibtracs_frame: pd.DataFrame,
    *,
    jtwc_source_path: str | Path = "<jtwc>",
    ibtracs_source_path: str | Path = "<ibtracs>",
) -> pd.DataFrame:
    """Return one explicit cross-check row per JTWC storm ID."""

    jtwc_summary = _build_jtwc_storm_summary(jtwc_frame, source_path=jtwc_source_path)
    crosswalk = build_ibtracs_crosswalk(ibtracs_frame, source_path=ibtracs_source_path)
    uses_usa_atcf_match = bool(crosswalk.attrs.get("uses_usa_atcf_match", False))

    report_rows: list[dict[str, object]] = []
    for storm in jtwc_summary.to_dict("records"):
        base_row = {
            "storm_id": storm["storm_id"],
            "season_jtwc": storm["season_jtwc"],
            "season_ibtracs": pd.NA,
            "storm_name_jtwc": storm["storm_name_jtwc"],
            "storm_name_ibtracs": pd.NA,
        }

        if storm["_season_conflict_jtwc"]:
            report_rows.append(
                {
                    **base_row,
                    "match_status": "jtwc_season_conflict",
                    "match_detail": f"JTWC storm spans multiple seasons: {storm['_season_candidates_jtwc']}",
                }
            )
            continue

        if storm["_name_conflict_jtwc"]:
            report_rows.append(
                {
                    **base_row,
                    "match_status": "jtwc_name_conflict",
                    "match_detail": (
                        "JTWC storm has multiple non-generic names: "
                        f"{storm['_storm_name_candidates_jtwc']}"
                    ),
                }
            )
            continue

        matches = crosswalk.loc[crosswalk["match_id_norm"] == storm["storm_id"]].reset_index(drop=True)
        if matches.empty:
            report_rows.append(
                {
                    **base_row,
                    "match_status": "missing_ibtracs_match",
                    "match_detail": _build_missing_ibtracs_match_detail(
                        storm,
                        crosswalk,
                        uses_usa_atcf_match=uses_usa_atcf_match,
                    ),
                }
            )
            continue

        if len(matches) > 1:
            candidates = matches.loc[:, ["season", "name"]].to_dict("records")
            report_rows.append(
                {
                    **base_row,
                    "match_status": "ambiguous_ibtracs_match",
                    "match_detail": f"Multiple IBTrACS season/name candidates found: {candidates}",
                }
            )
            continue

        match = matches.iloc[0]
        season_mismatch = int(storm["season_jtwc"]) != int(match["season"])
        jtwc_name_norm = storm["_storm_name_norm_jtwc"]
        ibtracs_name_norm = match["name_norm"]
        names_comparable = (
            jtwc_name_norm is not None
            and not pd.isna(jtwc_name_norm)
            and ibtracs_name_norm is not None
            and not pd.isna(ibtracs_name_norm)
        )
        name_mismatch = names_comparable and jtwc_name_norm != ibtracs_name_norm

        if season_mismatch and name_mismatch:
            status = "season_name_mismatch"
            detail = "JTWC season and storm_name disagree with the matched IBTrACS record."
        elif season_mismatch:
            status = "season_mismatch"
            detail = "JTWC season disagrees with the matched IBTrACS record."
        elif name_mismatch:
            status = "name_mismatch"
            detail = "JTWC storm_name disagrees with the matched IBTrACS record."
        else:
            status = "matched"
            detail = "JTWC storm_id/season/name are consistent with the matched IBTrACS record."

        report_rows.append(
            {
                **base_row,
                "season_ibtracs": int(match["season"]),
                "storm_name_ibtracs": match["name"],
                "match_status": status,
                "match_detail": detail,
            }
        )

    report = pd.DataFrame(report_rows, columns=IBTRACS_CROSSCHECK_REPORT_COLUMNS)
    if report.empty:
        return report

    report["season_jtwc"] = report["season_jtwc"].astype("Int16")
    report["season_ibtracs"] = report["season_ibtracs"].astype("Int16")
    return report.sort_values("storm_id").reset_index(drop=True)


