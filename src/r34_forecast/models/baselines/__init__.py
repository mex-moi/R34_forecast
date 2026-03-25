"""Reference baselines for R34 forecasting."""

from .linear_trend import predict_linear_trend
from .persistence import predict_persistence

__all__ = ["predict_linear_trend", "predict_persistence"]
