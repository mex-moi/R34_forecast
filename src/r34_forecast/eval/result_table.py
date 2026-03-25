"""Validation helpers for the frozen result-table export contract."""

from __future__ import annotations

import pandas as pd

from r34_forecast.data.contracts import RESULT_TABLE_V0_SCHEMA

RESULT_TABLE_REQUIRED_COLUMNS = RESULT_TABLE_V0_SCHEMA.field_names(required_only=True)
RESULT_TABLE_OPTIONAL_COLUMNS = tuple(
    field.name for field in RESULT_TABLE_V0_SCHEMA.fields if not field.required
)



def validate_result_table_frame(frame: pd.DataFrame) -> None:
    """Check the minimum schema expected by downstream export consumers."""

    missing = [column for column in RESULT_TABLE_REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        raise ValueError(f"Result table is missing required columns: {missing}")
