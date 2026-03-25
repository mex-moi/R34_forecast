"""Validation helpers for the storm manifest artifact."""

from __future__ import annotations

import pandas as pd

from r34_forecast.data.contracts import STORM_MANIFEST_V0_SCHEMA

MANIFEST_REQUIRED_COLUMNS = STORM_MANIFEST_V0_SCHEMA.field_names(required_only=True)
MANIFEST_OPTIONAL_COLUMNS = tuple(
    field.name for field in STORM_MANIFEST_V0_SCHEMA.fields if not field.required
)


def compute_r34_mean(frame: pd.DataFrame) -> pd.Series:
    """Compute the scalar R34 target from the four quadrant radii."""

    return frame.loc[:, ["r34_ne", "r34_se", "r34_sw", "r34_nw"]].mean(axis=1)



def validate_manifest_frame(frame: pd.DataFrame) -> None:
    """Check the minimum schema expected by downstream dataset builders."""

    missing = [column for column in MANIFEST_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Manifest is missing required columns: {missing}")
