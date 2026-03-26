"""Utilities for normalizing JTWC best-track label tables."""

from __future__ import annotations

import re
from io import StringIO
from pathlib import Path

import pandas as pd

JTWC_REQUIRED_COLUMNS = (
    "storm_id",
    "time",
    "lat",
    "lon",
    "vmax",
    "r34_ne",
    "r34_se",
    "r34_sw",
    "r34_nw",
)
JTWC_HEADER_SENTINEL_COLUMNS = ("storm_id", "time", "lat", "lon", "vmax")
JTWC_OPTIONAL_COLUMNS = ("storm_name",)
JTWC_NUMERIC_COLUMNS = (
    "lat",
    "lon",
    "vmax",
    "r34_ne",
    "r34_se",
    "r34_sw",
    "r34_nw",
)
JTWC_CANONICAL_COLUMN_ORDER = (
    "storm_id",
    "storm_name",
    "time",
    "lat",
    "lon",
    "vmax",
    "r34_ne",
    "r34_se",
    "r34_sw",
    "r34_nw",
)
_DELIMITER_CANDIDATES = (",", "\t", None)
_ATCF_BASIN_INDEX = 0
_ATCF_CYCLONE_NUMBER_INDEX = 1
_ATCF_TIME_INDEX = 2
_ATCF_TECHNIQUE_INDEX = 4
_ATCF_LAT_INDEX = 6
_ATCF_LON_INDEX = 7
_ATCF_VMAX_INDEX = 8
_ATCF_RADII_CODE_INDEX = 11
_ATCF_R34_NE_INDEX = 13
_ATCF_R34_SE_INDEX = 14
_ATCF_R34_SW_INDEX = 15
_ATCF_R34_NW_INDEX = 16
_ATCF_STORM_NAME_INDEX = 27
_ATCF_MIN_FIELD_COUNT = _ATCF_R34_NW_INDEX + 1
_ATCF_BASIN_PATTERN = re.compile(r"^[A-Z]{2}$")
_ATCF_CYCLONE_NUMBER_PATTERN = re.compile(r"^\d{1,2}$")
_ATCF_TIME_PATTERN = re.compile(r"^\d{10}$")
_ATCF_LAT_PATTERN = re.compile(r"^\d+[NS]$")
_ATCF_LON_PATTERN = re.compile(r"^\d+[EW]$")
_ATCF_NUMERIC_PATTERN = re.compile(r"^\d+$")
_ATCF_SOURCE_STEM_PATTERN = re.compile(r"^b(?P<basin>[a-z]{2})(?P<number>\d{2})(?P<year>\d{4})$", re.IGNORECASE)


def _format_error(prefix: str, path: str | Path, detail: str) -> str:
    return f"{prefix}: {Path(path)} ({detail})"


def _split_header_fields(line: str, delimiter: str | None) -> list[str]:
    if delimiter is None:
        return [token for token in re.split(r"\s+", line.strip()) if token]
    return [token.strip() for token in line.split(delimiter)]


def _normalize_header_fields(fields: list[str]) -> list[str]:
    return [field.strip().lower() for field in fields if field.strip()]


def _iter_non_empty_lines(lines: list[str]) -> list[tuple[int, str]]:
    return [(line_number, line) for line_number, line in enumerate(lines, start=1) if line.strip()]


def _detect_header(lines: list[str]) -> tuple[int, str | None] | None:
    for index, line in enumerate(lines):
        if not line.strip():
            continue

        for delimiter in _DELIMITER_CANDIDATES:
            normalized = _normalize_header_fields(_split_header_fields(line, delimiter))
            if set(JTWC_HEADER_SENTINEL_COLUMNS).issubset(normalized):
                return index, delimiter

    return None


def _read_detected_table(
    lines: list[str],
    header_index: int,
    delimiter: str | None,
    path: str | Path,
) -> pd.DataFrame:
    payload = "\n".join(lines[header_index:])
    read_kwargs = {
        "dtype": str,
        "keep_default_na": False,
        "skip_blank_lines": True,
        "engine": "python",
    }

    try:
        if delimiter is None:
            return pd.read_csv(StringIO(payload), sep=r"\s+", **read_kwargs)
        return pd.read_csv(StringIO(payload), sep=delimiter, **read_kwargs)
    except pd.errors.ParserError as exc:
        raise ValueError(
            _format_error(
                "unsupported_jtwc_format",
                path,
                f"failed to parse detected table ({exc})",
            )
        ) from exc


def _reorder_jtwc_columns(frame: pd.DataFrame) -> pd.DataFrame:
    preferred = [column for column in JTWC_CANONICAL_COLUMN_ORDER if column in frame.columns]
    extras = [column for column in frame.columns if column not in preferred]
    return frame.loc[:, preferred + extras]


def _raise_invalid_value(path: str | Path, column: str, invalid_rows: pd.Series, reason: str) -> None:
    sample_index = invalid_rows.index[0]
    sample_value = invalid_rows.iloc[0]
    raise ValueError(
        _format_error(
            "invalid_jtwc_value",
            path,
            f"column={column}, row={sample_index}, value={sample_value!r}, reason={reason}",
        )
    )


def _split_atcf_fields(line: str) -> list[str]:
    return [field.strip() for field in line.split(",")]


def _looks_like_atcf_layout(fields: list[str]) -> bool:
    if len(fields) < 3:
        return False

    return (
        bool(_ATCF_BASIN_PATTERN.fullmatch(fields[_ATCF_BASIN_INDEX]))
        and bool(_ATCF_CYCLONE_NUMBER_PATTERN.fullmatch(fields[_ATCF_CYCLONE_NUMBER_INDEX]))
        and bool(_ATCF_TIME_PATTERN.fullmatch(fields[_ATCF_TIME_INDEX]))
    )


def _validate_atcf_best_track_fields(fields: list[str]) -> str | None:
    if len(fields) < _ATCF_MIN_FIELD_COUNT:
        return (
            "ATCF row is too short for the required JTWC slots: "
            f"field_count={len(fields)}, expected_at_least={_ATCF_MIN_FIELD_COUNT}"
        )

    if not _looks_like_atcf_layout(fields):
        return "ATCF row does not match the expected basin/cyclone/time layout"

    if fields[_ATCF_TECHNIQUE_INDEX].upper() != "BEST":
        return "ATCF row does not contain a usable BEST-track record"

    if not _ATCF_LAT_PATTERN.fullmatch(fields[_ATCF_LAT_INDEX]):
        return f"expected ATCF latitude at field[{_ATCF_LAT_INDEX}]"

    if not _ATCF_LON_PATTERN.fullmatch(fields[_ATCF_LON_INDEX]):
        return f"expected ATCF longitude at field[{_ATCF_LON_INDEX}]"

    numeric_field_indexes = (
        _ATCF_VMAX_INDEX,
        _ATCF_RADII_CODE_INDEX,
        _ATCF_R34_NE_INDEX,
        _ATCF_R34_SE_INDEX,
        _ATCF_R34_SW_INDEX,
        _ATCF_R34_NW_INDEX,
    )
    for index in numeric_field_indexes:
        if not _ATCF_NUMERIC_PATTERN.fullmatch(fields[index]):
            return f"expected a numeric value at field[{index}]"

    return None


def _atcf_row_signature(record: dict[str, object]) -> tuple[object, ...]:
    return tuple(record[column] for column in JTWC_CANONICAL_COLUMN_ORDER)


def _atcf_row_has_zero_r34(record: dict[str, object]) -> bool:
    return all(str(record[column]).strip() == "0" for column in ("r34_ne", "r34_se", "r34_sw", "r34_nw"))


def _select_atcf_manifest_rows(
    records: list[dict[str, object]],
    *,
    path: str | Path,
) -> list[dict[str, object]]:
    grouped: dict[tuple[str, str], list[dict[str, object]]] = {}
    for record in records:
        key = (str(record["storm_id"]), str(record["time"]))
        grouped.setdefault(key, []).append(record)

    selected: list[dict[str, object]] = []
    for (storm_id, time), group in grouped.items():
        primary_rows = [record for record in group if record["_radii_code"] == "34"]
        if primary_rows:
            signatures = {_atcf_row_signature(record) for record in primary_rows}
            if len(signatures) > 1:
                raise ValueError(
                    _format_error(
                        "unsupported_jtwc_format",
                        path,
                        f"multiple distinct 34-kt ATCF rows found for storm_id={storm_id}, time={time}",
                    )
                )
            selected.append(primary_rows[0])
            continue

        placeholder_rows = [record for record in group if record["_radii_code"] == "0"]
        if placeholder_rows:
            invalid_placeholder = next(
                (record for record in placeholder_rows if not _atcf_row_has_zero_r34(record)),
                None,
            )
            if invalid_placeholder is not None:
                raise ValueError(
                    _format_error(
                        "unsupported_jtwc_format",
                        path,
                        (
                            f"line={invalid_placeholder['_line_number']}, storm_id={storm_id}, time={time}, "
                            "ATCF zero-radius placeholder row must keep all R34 quadrants at 0"
                        ),
                    )
                )

            signatures = {_atcf_row_signature(record) for record in placeholder_rows}
            if len(signatures) > 1:
                raise ValueError(
                    _format_error(
                        "unsupported_jtwc_format",
                        path,
                        f"multiple distinct zero-radius placeholder rows found for storm_id={storm_id}, time={time}",
                    )
                )
            selected.append(placeholder_rows[0])
            continue

        sample_record = group[0]
        raise ValueError(
            _format_error(
                "unsupported_jtwc_format",
                path,
                (
                    f"line={sample_record['_line_number']}, storm_id={storm_id}, time={time}, "
                    "no usable 34-kt or zero-radius placeholder BEST-track row was found"
                ),
            )
        )

    return selected


def _probe_headerless_atcf(lines: list[str]) -> tuple[bool, bool]:
    saw_atcf_layout = False
    saw_best_track = False
    for _, line in _iter_non_empty_lines(lines):
        fields = _split_atcf_fields(line)
        if _looks_like_atcf_layout(fields):
            saw_atcf_layout = True
            if _validate_atcf_best_track_fields(fields) is None:
                saw_best_track = True
                break

    return saw_atcf_layout, saw_best_track


def _parse_headerless_atcf_table(lines: list[str], path: str | Path) -> pd.DataFrame:
    records: list[dict[str, object]] = []
    for line_number, line in _iter_non_empty_lines(lines):
        fields = _split_atcf_fields(line)
        reason = _validate_atcf_best_track_fields(fields)
        if reason is not None:
            raise ValueError(
                _format_error(
                    "unsupported_jtwc_format",
                    path,
                    f"line={line_number}, {reason}",
                )
            )

        records.append(
            {
                "storm_id": (
                    f"{fields[_ATCF_BASIN_INDEX]}"
                    f"{fields[_ATCF_CYCLONE_NUMBER_INDEX].zfill(2)}"
                    f"{fields[_ATCF_TIME_INDEX][:4]}"
                ),
                "storm_name": fields[_ATCF_STORM_NAME_INDEX] if len(fields) > _ATCF_STORM_NAME_INDEX else "",
                "time": fields[_ATCF_TIME_INDEX],
                "lat": fields[_ATCF_LAT_INDEX],
                "lon": fields[_ATCF_LON_INDEX],
                "vmax": fields[_ATCF_VMAX_INDEX],
                "r34_ne": fields[_ATCF_R34_NE_INDEX],
                "r34_se": fields[_ATCF_R34_SE_INDEX],
                "r34_sw": fields[_ATCF_R34_SW_INDEX],
                "r34_nw": fields[_ATCF_R34_NW_INDEX],
                "_radii_code": fields[_ATCF_RADII_CODE_INDEX],
                "_line_number": line_number,
            }
        )

    if not records:
        raise ValueError(
            _format_error(
                "unsupported_jtwc_format",
                path,
                "detected an ATCF-like file but found no usable BEST-track rows",
            )
        )

    selected = _select_atcf_manifest_rows(records, path=path)
    canonical_records = [
        {column: record[column] for column in JTWC_CANONICAL_COLUMN_ORDER}
        for record in selected
    ]
    return pd.DataFrame.from_records(canonical_records)


def _stable_storm_id_from_source_path(source_path: str | Path) -> str | None:
    path = Path(source_path)
    if path.suffix.lower() != ".dat":
        return None

    match = _ATCF_SOURCE_STEM_PATTERN.fullmatch(path.stem)
    if match is None:
        return None

    return f"{match.group('basin').upper()}{match.group('number')}{match.group('year')}"


def _coerce_time_series(values: pd.Series, *, source_path: str | Path) -> pd.Series:
    time_text = values.astype(str).str.strip()
    parsed = pd.Series(pd.NaT, index=values.index, dtype="datetime64[ns, UTC]")
    atcf_mask = time_text.str.fullmatch(_ATCF_TIME_PATTERN).fillna(False)

    if atcf_mask.any():
        parsed.loc[atcf_mask] = pd.to_datetime(
            time_text.loc[atcf_mask],
            format="%Y%m%d%H",
            errors="coerce",
            utc=True,
        )

    if (~atcf_mask).any():
        parsed.loc[~atcf_mask] = pd.to_datetime(time_text.loc[~atcf_mask], errors="coerce", utc=True)

    if parsed.isna().any():
        _raise_invalid_value(
            source_path,
            "time",
            values.loc[parsed.isna()],
            "expected a UTC-compatible timestamp",
        )

    return parsed.astype("datetime64[ns, UTC]")


def _decode_atcf_coordinate(value: str, *, positive_suffix: str, negative_suffix: str) -> float | None:
    text = str(value).strip().upper()
    if len(text) < 2:
        return None

    suffix = text[-1]
    if suffix not in {positive_suffix, negative_suffix}:
        return None

    magnitude = text[:-1]
    if not magnitude.isdigit():
        return None

    sign = -1.0 if suffix == negative_suffix else 1.0
    return sign * (float(magnitude) / 10.0)


def _coerce_coordinate_series(
    values: pd.Series,
    *,
    column: str,
    positive_suffix: str,
    negative_suffix: str,
    source_path: str | Path,
) -> pd.Series:
    decoded = values.map(
        lambda value: _decode_atcf_coordinate(
            value,
            positive_suffix=positive_suffix,
            negative_suffix=negative_suffix,
        )
    )
    numeric_input = values.astype(object)
    numeric_input.loc[decoded.notna()] = decoded.loc[decoded.notna()]
    numeric_values = pd.to_numeric(numeric_input, errors="coerce")
    if numeric_values.isna().any():
        _raise_invalid_value(
            source_path,
            column,
            values.loc[numeric_values.isna()],
            "expected a decimal degree or ATCF coordinate value",
        )

    return numeric_values.astype("float32")


def _coerce_numeric_series(values: pd.Series, *, column: str, source_path: str | Path) -> pd.Series:
    numeric_values = pd.to_numeric(values, errors="coerce")
    if numeric_values.isna().any():
        _raise_invalid_value(
            source_path,
            column,
            values.loc[numeric_values.isna()],
            "expected a numeric value",
        )

    return numeric_values.astype("float32")


def standardize_jtwc_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Lower-case and trim columns before downstream schema checks."""

    renamed = {column: column.strip().lower() for column in frame.columns}
    return frame.rename(columns=renamed)


def require_jtwc_columns(frame: pd.DataFrame) -> None:
    """Raise a helpful error if a normalized JTWC table misses required fields."""

    missing = [column for column in JTWC_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"missing_jtwc_columns: required columns are missing from the JTWC table: {missing}")


def coerce_jtwc_canonical_types(frame: pd.DataFrame, *, source_path: str | Path = "<dataframe>") -> pd.DataFrame:
    """Coerce parsed JTWC records into canonical downstream dtypes and semantics."""

    from r34_forecast.data.labels.ibtracs import normalize_storm_id

    result = standardize_jtwc_columns(frame.copy())
    require_jtwc_columns(result)

    stable_storm_id = _stable_storm_id_from_source_path(source_path)
    if stable_storm_id is not None:
        result["storm_id"] = normalize_storm_id(stable_storm_id)
    else:
        storm_id = result["storm_id"].astype(str).str.strip()
        if (storm_id == "").any():
            _raise_invalid_value(
                source_path,
                "storm_id",
                result.loc[storm_id == "", "storm_id"],
                "blank storm identifier",
            )
        result["storm_id"] = storm_id.map(normalize_storm_id)

    if "storm_name" in result.columns:
        storm_name = result["storm_name"].fillna("").astype(str).str.strip()
        result["storm_name"] = storm_name.mask(storm_name == "")

    result["time"] = _coerce_time_series(result["time"], source_path=source_path)
    result["lat"] = _coerce_coordinate_series(
        result["lat"],
        column="lat",
        positive_suffix="N",
        negative_suffix="S",
        source_path=source_path,
    )
    result["lon"] = _coerce_coordinate_series(
        result["lon"],
        column="lon",
        positive_suffix="E",
        negative_suffix="W",
        source_path=source_path,
    )
    for column in ("vmax", "r34_ne", "r34_se", "r34_sw", "r34_nw"):
        result[column] = _coerce_numeric_series(result[column], column=column, source_path=source_path)

    return _reorder_jtwc_columns(result)


def parse_best_track_table(path: str | Path) -> pd.DataFrame:
    """Parse a JTWC best-track export into a normalized DataFrame.

    The parser supports a small set of delimiter/header variants while keeping the
    canonical downstream column contract fixed.
    """

    path = Path(path)
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    header = _detect_header(lines)
    if header is not None:
        header_index, delimiter = header
        frame = _read_detected_table(lines, header_index, delimiter, path)
    else:
        saw_atcf_layout, saw_atcf_best_track = _probe_headerless_atcf(lines)
        if saw_atcf_best_track:
            frame = _parse_headerless_atcf_table(lines, path)
        elif saw_atcf_layout:
            raise ValueError(
                _format_error(
                    "unsupported_jtwc_format",
                    path,
                    "detected an ATCF-like file but found no usable BEST-track rows",
                )
            )
        else:
            raise ValueError(
                _format_error(
                    "unsupported_jtwc_format",
                    path,
                    "could not locate a header containing the JTWC sentinel columns or a headerless ATCF BEST-track layout",
                )
            )
    frame = standardize_jtwc_columns(frame)
    require_jtwc_columns(frame)
    return _reorder_jtwc_columns(frame)

