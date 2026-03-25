"""Dataset-side contracts built from the frozen sample index."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import pandas as pd


@dataclass(frozen=True)
class R34SequenceSample:
    """A single sequence sample contract shared by training code."""

    sample_id: str
    storm_id: str
    t0: str
    input_times: list[str]
    targets: dict[str, float]
    metadata: dict[str, Any]



def _coerce_list(value: object) -> list[object]:
    """Normalize list-like fields that may arrive from parquet or CSV fixtures."""

    if isinstance(value, list):
        return value
    if isinstance(value, tuple):
        return list(value)
    if value is None:
        return []
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return []
        try:
            parsed = json.loads(stripped)
        except json.JSONDecodeError:
            return [value]
        return parsed if isinstance(parsed, list) else [parsed]
    if pd.isna(value):
        return []
    return [value]


class SampleIndexDataset:
    """A light wrapper around a sample-index table."""

    def __init__(self, frame: pd.DataFrame, target_columns: list[str]) -> None:
        self.frame = frame.reset_index(drop=True)
        self.target_columns = target_columns

    def __len__(self) -> int:
        return len(self.frame)

    def __getitem__(self, index: int) -> R34SequenceSample:
        row = self.frame.iloc[index]
        targets = {column: float(row[column]) for column in self.target_columns if column in row}
        metadata = {
            "split": row.get("split"),
            "storm_name": row.get("storm_name"),
            "basin": row.get("basin"),
            "season": row.get("season"),
            "image_cube_id": row.get("image_cube_id"),
            "current_r34": row.get("current_r34"),
            "history_r34": _coerce_list(row.get("history_r34", [])),
        }
        return R34SequenceSample(
            sample_id=str(row.get("sample_id", index)),
            storm_id=str(row["storm_id"]),
            t0=str(row["t0"]),
            input_times=[str(value) for value in _coerce_list(row.get("input_times", []))],
            targets=targets,
            metadata=metadata,
        )
