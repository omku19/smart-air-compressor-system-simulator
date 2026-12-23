"""Illustrative compressor operating limits and simulation scenarios.

These values are starting points for a classroom simulation. They must be
calibrated against the operating manual and measured data for a real compressor.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class SensorSpec:
    key: str
    label: str
    unit: str
    minimum: float
    maximum: float
    default: float
    normal_min: float
    normal_max: float
    warning_min: float | None
    warning_max: float | None
    critical_min: float | None
    critical_max: float | None
    weight: float
    step: float
    decimals: int
    variation: float


SENSORS: tuple[SensorSpec, ...] = (
    SensorSpec(
        "temperature", "Temperature", "°C", 20, 120, 65, 35, 75,
        30, 85, 25, 100, 0.25, 0.5, 1, 1.0,
    ),
    SensorSpec(
        "vibration", "Vibration", "mm/s RMS", 0, 25, 3.5, 0, 5,
        None, 8, None, 12, 0.25, 0.1, 1, 0.18,
    ),
    SensorSpec(
        "pressure", "Pressure", "bar", 0, 12, 7, 6.5, 8.5,
        5.5, 9.5, 3, 11, 0.20, 0.1, 1, 0.08,
    ),
    SensorSpec(
        "current", "Current", "A", 0, 40, 12, 8, 18,
        5, 24, 2, 32, 0.15, 0.1, 1, 0.25,
    ),
    SensorSpec(
        "rpm", "RPM", "RPM", 0, 3000, 1450, 1200, 1600,
        1000, 1800, 700, 2300, 0.15, 10, 0, 12,
    ),
)

SENSOR_BY_KEY = {sensor.key: sensor for sensor in SENSORS}
DEFAULT_READINGS = {sensor.key: sensor.default for sensor in SENSORS}
MAX_HISTORY_POINTS = 120

PRESETS: dict[str, dict[str, float]] = {
    "Normal operation": DEFAULT_READINGS,
    "High temperature": {
        **DEFAULT_READINGS,
        "temperature": 99,
    },
    "Excessive vibration": {
        **DEFAULT_READINGS,
        "vibration": 14,
    },
    "Low pressure": {
        **DEFAULT_READINGS,
        "pressure": 4,
    },
    "Electrical overload": {
        **DEFAULT_READINGS,
        "current": 35,
    },
    "Critical machine condition": {
        "temperature": 115,
        "vibration": 20,
        "pressure": 2,
        "current": 36,
        "rpm": 2700,
    },
}

NORMAL_SUMMARY = (
    "All monitored parameters are within configured operating limits. "
    "Compressor operating normally."
)
