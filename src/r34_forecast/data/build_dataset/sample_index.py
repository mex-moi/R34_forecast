"""Contracts for forecast-sample indices and split checks."""

from __future__ import annotations

import pandas as pd

from r34_forecast.data.contracts import DEFAULT_HORIZONS_HOURS, SAMPLE_INDEX_V0_SCHEMA

SAMPLE_INDEX_REQUIRED_COLUMNS = SAMPLE_INDEX_V0_SCHEMA.field_names(required_only=True)
SAMPLE_INDEX_OPTIONAL_COLUMNS = tuple(
    field.name for field in SAMPLE_INDEX_V0_SCHEMA.fields if not field.required
)
SAMPLE_INDEX_TARGET_COLUMNS = tuple(
    field.name for field in SAMPLE_INDEX_V0_SCHEMA.fields if field.name.startswith("target_r34_")
)


def target_column_name(horizon_hours: int) -> str:
    """Build the canonical target column name for a forecast horizon."""

    return f"target_r34_{horizon_hours}h"



def build_target_column_map(horizons_hours: list[int] | tuple[int, ...]) -> dict[int, str]:
    """Map horizon hours to target column names."""

    return {horizon: target_column_name(horizon) for horizon in horizons_hours}


DEFAULT_TARGET_COLUMN_MAP = build_target_column_map(DEFAULT_HORIZONS_HOURS)



def validate_sample_index_frame(frame: pd.DataFrame) -> None:
    """Check the minimum schema expected by downstream training and eval code."""

    missing = [column for column in SAMPLE_INDEX_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Sample index is missing required columns: {missing}")

    validate_split_non_overlap(frame)



def validate_split_non_overlap(frame: pd.DataFrame) -> None:
    """Ensure the same storm does not appear in multiple dataset splits."""

    required = {"storm_id", "split"}
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"Sample index is missing required columns: {missing}")

    split_count = frame.groupby("storm_id")["split"].nunique()
    leaking = split_count[split_count > 1]
    if not leaking.empty:
        raise ValueError(f"Split leakage detected for storms: {list(leaking.index)}")
