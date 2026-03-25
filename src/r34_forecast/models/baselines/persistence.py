"""Persistence baseline for multi-horizon R34 forecasts."""

from __future__ import annotations

import numpy as np


def predict_persistence(current_r34: np.ndarray, horizons_hours: list[int] | tuple[int, ...]) -> np.ndarray:
    """Repeat the current analyzed R34 across all forecast horizons."""

    current = np.asarray(current_r34, dtype=float)
    repeated = np.repeat(current[..., None], len(horizons_hours), axis=-1)
    return np.maximum(repeated, 0.0)
