"""Geometry helpers for dual-scale storm-centered crops."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CropWindow:
    """Pixel-space square crop definition."""

    x_min: int
    x_max: int
    y_min: int
    y_max: int


def build_centered_window(center_x: int, center_y: int, size_px: int) -> CropWindow:
    """Return a centered square crop window for a given pixel center."""

    if size_px <= 0:
        raise ValueError("size_px must be positive")

    half = size_px // 2
    return CropWindow(
        x_min=center_x - half,
        x_max=center_x + half,
        y_min=center_y - half,
        y_max=center_y + half,
    )
