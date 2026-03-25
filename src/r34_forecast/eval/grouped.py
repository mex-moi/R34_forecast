"""Grouped evaluation helpers for regime-wise error tables."""

from __future__ import annotations

import pandas as pd

from .metrics import build_metric_dict


def build_grouped_metric_table(
    frame: pd.DataFrame,
    truth_column: str,
    pred_column: str,
    group_column: str,
) -> pd.DataFrame:
    """Compute a metric table for one grouping variable."""

    records: list[dict[str, object]] = []
    for group_name, group_frame in frame.groupby(group_column):
        metrics = build_metric_dict(group_frame[truth_column], group_frame[pred_column])
        records.append({"group": group_name, "count": len(group_frame), **metrics})
    return pd.DataFrame.from_records(records)
