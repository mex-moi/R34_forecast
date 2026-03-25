"""Metadata helpers for Himawari-8/9 AHI imagery."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Final

CHANNEL_METADATA: Final[dict[str, dict[str, str]]] = {
    "B08": {"wavelength_um": "6.2", "role": "upper_tropospheric_water_vapor"},
    "B09": {"wavelength_um": "6.9", "role": "mid_tropospheric_water_vapor"},
    "B10": {"wavelength_um": "7.3", "role": "lower_tropospheric_water_vapor"},
    "B11": {"wavelength_um": "8.6", "role": "cloud_microphysics"},
    "B13": {"wavelength_um": "10.4", "role": "clean_ir_window"},
    "B15": {"wavelength_um": "12.4", "role": "split_window"},
}


def build_hourly_frame_schedule(
    valid_time: datetime,
    history_hours: int,
    frame_interval_hours: int = 1,
) -> list[datetime]:
    """Return the ordered frame timestamps for a single training sample."""

    if history_hours < 0:
        raise ValueError("history_hours must be non-negative")
    if frame_interval_hours <= 0:
        raise ValueError("frame_interval_hours must be positive")

    frame_count = history_hours // frame_interval_hours
    start_time = valid_time - timedelta(hours=history_hours)
    return [
        start_time + timedelta(hours=step * frame_interval_hours)
        for step in range(frame_count + 1)
    ]
