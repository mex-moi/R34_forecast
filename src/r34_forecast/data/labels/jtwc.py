"""Utilities for normalizing JTWC best-track label tables."""

from __future__ import annotations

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


def standardize_jtwc_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Lower-case and trim columns before downstream schema checks."""

    renamed = {column: column.strip().lower() for column in frame.columns}
    return frame.rename(columns=renamed)


def require_jtwc_columns(frame: pd.DataFrame) -> None:
    """Raise a helpful error if a normalized JTWC table misses required fields."""

    missing = [column for column in JTWC_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"JTWC table is missing required columns: {missing}")


def parse_best_track_table(path: str | Path) -> pd.DataFrame:
    """Parse a JTWC best-track export into a normalized DataFrame.

    The exact parser is intentionally left open because JTWC file layouts can vary
    across releases. This function is the agreed boundary for thread 1.
    """

    raise NotImplementedError(f"Implement JTWC parsing for file: {path}")
