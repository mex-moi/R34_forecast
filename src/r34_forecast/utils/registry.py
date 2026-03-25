"""Helpers for appending rows to the experiment registry."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class ExperimentRecord:
    run_id: str
    stage: str
    data_version: str
    model_name: str
    config: str
    key_result: str
    status: str
    notes: str = ""


EXPERIMENT_REGISTRY_COLUMNS = tuple(ExperimentRecord.__dataclass_fields__.keys())



def append_experiment_record(path: str | Path, record: ExperimentRecord) -> pd.DataFrame:
    """Append a structured row to the canonical CSV experiment registry."""

    registry_path = Path(path)
    if registry_path.suffix.lower() != ".csv":
        raise ValueError("Experiment registry must use the canonical .csv format.")

    registry_path.parent.mkdir(parents=True, exist_ok=True)
    if registry_path.exists():
        frame = pd.read_csv(registry_path)
    else:
        frame = pd.DataFrame(columns=EXPERIMENT_REGISTRY_COLUMNS)

    frame = pd.concat([frame, pd.DataFrame([asdict(record)])], ignore_index=True)
    frame.to_csv(registry_path, index=False)
    return frame
