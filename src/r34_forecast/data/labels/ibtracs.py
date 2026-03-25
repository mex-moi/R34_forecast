"""Helpers for IBTrACS cross-checks and storm ID harmonization."""

from __future__ import annotations

import pandas as pd


def normalize_storm_id(value: str) -> str:
    """Create a stable storm identifier for joins across sources."""

    return value.strip().upper().replace(" ", "")


def build_ibtracs_crosswalk(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a minimal crosswalk table for storm IDs and timestamps."""

    required = {"sid", "season", "name"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"IBTrACS frame is missing required columns: {missing}")

    result = frame.loc[:, ["sid", "season", "name"]].copy()
    result["sid_norm"] = result["sid"].map(normalize_storm_id)
    return result.drop_duplicates().reset_index(drop=True)
