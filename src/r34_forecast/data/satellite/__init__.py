"""Satellite metadata and crop geometry helpers."""

from .crop import CropWindow, build_centered_window
from .himawari import CHANNEL_METADATA, build_hourly_frame_schedule

__all__ = [
    "CHANNEL_METADATA",
    "CropWindow",
    "build_centered_window",
    "build_hourly_frame_schedule",
]
