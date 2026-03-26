"""Builders and validation helpers for the storm manifest artifact."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from r34_forecast.data.contracts import STORM_MANIFEST_V0_SCHEMA
from r34_forecast.data.labels.ibtracs import crosscheck_jtwc_with_ibtracs, season_from_storm_id_series
from r34_forecast.data.labels.jtwc import coerce_jtwc_canonical_types, parse_best_track_table

MANIFEST_COLUMN_ORDER = STORM_MANIFEST_V0_SCHEMA.field_names()
MANIFEST_PRIMARY_KEY = ("storm_id", "time")
MANIFEST_REQUIRED_COLUMNS = STORM_MANIFEST_V0_SCHEMA.field_names(required_only=True)
MANIFEST_OPTIONAL_COLUMNS = tuple(
    field.name for field in STORM_MANIFEST_V0_SCHEMA.fields if not field.required
)
_IBTRACS_SUPPORTED_SUFFIXES = (".csv", ".parquet")


def _collect_files(path: str | Path, *, allowed_suffixes: tuple[str, ...] | None) -> list[Path]:
    source = Path(path)
    if not source.exists():
        return []

    if source.is_file():
        if allowed_suffixes is None or source.suffix.lower() in allowed_suffixes:
            return [source]
        return []

    if not source.is_dir():
        return []

    files = [candidate for candidate in source.rglob("*") if candidate.is_file()]
    if allowed_suffixes is None:
        return sorted(files)

    return sorted(candidate for candidate in files if candidate.suffix.lower() in allowed_suffixes)



def collect_jtwc_input_paths(path: str | Path) -> list[Path]:
    """Return JTWC raw files from a file override or a canonical raw directory."""

    return _collect_files(path, allowed_suffixes=None)



def collect_ibtracs_input_paths(path: str | Path) -> list[Path]:
    """Return IBTrACS source files from a file override or a canonical raw directory."""

    return _collect_files(path, allowed_suffixes=_IBTRACS_SUPPORTED_SUFFIXES)



def _load_ibtracs_frame(source_path: str | Path) -> pd.DataFrame:
    files = collect_ibtracs_input_paths(source_path)
    if not files:
        raise ValueError(f"missing_ibtracs_input_files: no readable IBTrACS files were found at {Path(source_path)}")

    frames: list[pd.DataFrame] = []
    for path in files:
        if path.suffix.lower() == ".csv":
            frames.append(pd.read_csv(path, dtype=str, low_memory=False, keep_default_na=False))
        elif path.suffix.lower() == ".parquet":
            frames.append(pd.read_parquet(path))
        else:
            raise ValueError(f"unsupported_ibtracs_format: {path}")

    return pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0].copy()



def compute_r34_mean(frame: pd.DataFrame) -> pd.Series:
    """Compute the scalar R34 target from the four quadrant radii."""

    return frame.loc[:, ["r34_ne", "r34_se", "r34_sw", "r34_nw"]].mean(axis=1)



def assemble_storm_manifest_frame(
    frame: pd.DataFrame,
    *,
    basin: str,
    label_source: str = "jtwc",
) -> pd.DataFrame:
    """Project a canonical JTWC frame into the frozen storm_manifest_v0 layout."""

    result = frame.copy()
    if "storm_name" not in result.columns:
        result["storm_name"] = pd.NA

    result["season"] = season_from_storm_id_series(
        result["storm_id"],
        source_path="<storm_manifest>",
        error_prefix="invalid_manifest_value",
    )
    result["basin"] = str(basin)
    result["r34_mean"] = compute_r34_mean(result).astype("float32")
    result["source"] = str(label_source)

    result = result.loc[:, list(MANIFEST_COLUMN_ORDER)].copy()
    result = result.sort_values(["storm_id", "time"]).reset_index(drop=True)
    return result



def build_storm_manifest(
    jtwc_source_path: str | Path,
    *,
    ibtracs_source_path: str | Path,
    basin: str,
    label_source: str = "jtwc",
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build a storm manifest candidate and the paired IBTrACS cross-check report."""

    jtwc_files = collect_jtwc_input_paths(jtwc_source_path)
    if not jtwc_files:
        raise ValueError(f"missing_jtwc_input_files: no JTWC raw files were found at {Path(jtwc_source_path)}")

    canonical_frames = [
        coerce_jtwc_canonical_types(parse_best_track_table(path), source_path=path)
        for path in jtwc_files
    ]
    canonical = pd.concat(canonical_frames, ignore_index=True) if len(canonical_frames) > 1 else canonical_frames[0].copy()
    canonical = canonical.sort_values(["storm_id", "time"]).reset_index(drop=True)

    ibtracs = _load_ibtracs_frame(ibtracs_source_path)
    crosscheck_report = crosscheck_jtwc_with_ibtracs(
        canonical,
        ibtracs,
        jtwc_source_path=jtwc_source_path,
        ibtracs_source_path=ibtracs_source_path,
    )

    manifest = assemble_storm_manifest_frame(canonical, basin=basin, label_source=label_source)
    validate_manifest_frame(manifest)
    return manifest, crosscheck_report



def summarize_crosscheck_report(report: pd.DataFrame) -> dict[str, int]:
    """Return a compact count summary keyed by match status."""

    if report.empty:
        return {}

    counts = report["match_status"].value_counts().sort_index()
    return {str(status): int(count) for status, count in counts.items()}



def write_storm_manifest(frame: pd.DataFrame, output_path: str | Path) -> Path:
    """Write a validated manifest frame to parquet."""

    validate_manifest_frame(frame)
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_parquet(path, index=False)
    return path



def validate_manifest_frame(frame: pd.DataFrame) -> None:
    """Check the minimum schema expected by downstream dataset builders."""

    missing = [column for column in MANIFEST_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Manifest is missing required columns: {missing}")

    null_required = [column for column in MANIFEST_REQUIRED_COLUMNS if frame[column].isna().any()]
    if null_required:
        raise ValueError(f"Manifest has null values in required columns: {null_required}")

    duplicate_mask = frame.duplicated(subset=list(MANIFEST_PRIMARY_KEY), keep=False)
    if duplicate_mask.any():
        duplicate_keys = (
            frame.loc[duplicate_mask, list(MANIFEST_PRIMARY_KEY)]
            .drop_duplicates()
            .sort_values(list(MANIFEST_PRIMARY_KEY))
            .reset_index(drop=True)
        )
        first_conflict = duplicate_keys.iloc[0]
        raise ValueError(
            "Manifest primary key is not unique: "
            f"duplicate_key_count={len(duplicate_keys)}, "
            f"duplicate_row_count={int(duplicate_mask.sum())}, "
            f"first_conflict=(storm_id={first_conflict['storm_id']!r}, time={first_conflict['time']!r})"
        )

