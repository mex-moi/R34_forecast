"""Linear-trend baseline derived from recent R34 history."""

from __future__ import annotations

import numpy as np


def predict_linear_trend(
    history_r34: np.ndarray,
    horizons_hours: list[int] | tuple[int, ...],
    history_step_hours: int = 6,
    clamp_non_negative: bool = True,
) -> np.ndarray:
    """Forecast future R34 with a simple line fitted to the available history."""

    history = np.asarray(history_r34, dtype=float)
    if history.shape[-1] < 2:
        raise ValueError("history_r34 must contain at least two time steps")
    if history_step_hours <= 0:
        raise ValueError("history_step_hours must be positive")

    slope_per_step = (history[..., -1] - history[..., 0]) / (history.shape[-1] - 1)
    future_steps = np.asarray(horizons_hours, dtype=float) / history_step_hours
    predictions = history[..., -1, None] + slope_per_step[..., None] * future_steps
    if clamp_non_negative:
        predictions = np.maximum(predictions, 0.0)
    return predictions
