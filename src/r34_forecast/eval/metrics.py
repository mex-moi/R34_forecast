"""Core regression metrics used throughout the project."""

from __future__ import annotations

import numpy as np


def _to_numpy(values: np.ndarray) -> np.ndarray:
    return np.asarray(values, dtype=float)


def metric_mae(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true_np = _to_numpy(y_true)
    y_pred_np = _to_numpy(y_pred)
    return float(np.mean(np.abs(y_true_np - y_pred_np)))


def metric_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true_np = _to_numpy(y_true)
    y_pred_np = _to_numpy(y_pred)
    return float(np.sqrt(np.mean((y_true_np - y_pred_np) ** 2)))


def metric_bias(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true_np = _to_numpy(y_true)
    y_pred_np = _to_numpy(y_pred)
    return float(np.mean(y_pred_np - y_true_np))


def metric_corr(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    y_true_np = _to_numpy(y_true)
    y_pred_np = _to_numpy(y_pred)
    if y_true_np.size < 2:
        return float("nan")
    if np.std(y_true_np) == 0 or np.std(y_pred_np) == 0:
        return float("nan")
    return float(np.corrcoef(y_true_np, y_pred_np)[0, 1])


def build_metric_dict(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    return {
        "mae": metric_mae(y_true, y_pred),
        "rmse": metric_rmse(y_true, y_pred),
        "bias": metric_bias(y_true, y_pred),
        "corr": metric_corr(y_true, y_pred),
    }
