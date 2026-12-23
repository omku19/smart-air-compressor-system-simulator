"""Deterministic rule-based health scoring for simulated sensor readings."""

from dataclasses import dataclass

import numpy as np

from config import SENSOR_BY_KEY, SENSORS, SensorSpec


@dataclass(frozen=True)
class HealthResult:
    score: float
    condition: str
    sensor_scores: dict[str, float]
    penalties: dict[str, float]


def _outside_distance(value: float, boundary: float) -> float:
    return abs(value - boundary)


def _severity_penalty(
    value: float,
    normal_edge: float,
    warning_edge: float | None,
    critical_edge: float | None,
    physical_edge: float,
) -> float:
    """Scale distance outside the normal band into a 0–100 sensor penalty."""
    distance = _outside_distance(value, normal_edge)
    if distance == 0:
        return 0.0

    warning_distance = (
        _outside_distance(warning_edge, normal_edge)
        if warning_edge is not None
        else 0.0
    )
    critical_distance = (
        _outside_distance(critical_edge, normal_edge)
        if critical_edge is not None
        else warning_distance
    )
    physical_distance = _outside_distance(physical_edge, normal_edge)

    if warning_distance > 0 and distance <= warning_distance:
        return 20.0 * distance / warning_distance
    if critical_distance > warning_distance and distance <= critical_distance:
        progress = (distance - warning_distance) / (
            critical_distance - warning_distance
        )
        return 20.0 + 65.0 * progress
    if critical_distance > warning_distance:
        progress = min(
            (distance - critical_distance)
            / max(physical_distance - critical_distance, 1e-9),
            1.0,
        )
        return 85.0 + 15.0 * progress

    return min(100.0 * distance / max(physical_distance, 1e-9), 100.0)


def sensor_penalty(sensor: SensorSpec, value: float) -> float:
    """Return a sensor's penalty based on its normal, warning and critical bands."""
    if sensor.normal_min <= value <= sensor.normal_max:
        return 0.0
    if value < sensor.normal_min:
        return _severity_penalty(
            value,
            sensor.normal_min,
            sensor.warning_min,
            sensor.critical_min,
            sensor.minimum,
        )
    return _severity_penalty(
        value,
        sensor.normal_max,
        sensor.warning_max,
        sensor.critical_max,
        sensor.maximum,
    )


def sensor_severity(sensor: SensorSpec, value: float) -> str:
    """Classify a reading against configured warning and critical thresholds."""
    if (
        sensor.critical_min is not None
        and value <= sensor.critical_min
    ) or (
        sensor.critical_max is not None
        and value >= sensor.critical_max
    ):
        return "critical"
    if (
        sensor.warning_min is not None
        and value < sensor.warning_min
    ) or (
        sensor.warning_max is not None
        and value > sensor.warning_max
    ):
        return "warning"
    return "normal"


def condition_from_score(score: float) -> str:
    if score >= 80:
        return "GOOD"
    if score >= 50:
        return "NEEDS ATTENTION"
    return "BAD"


def calculate_health(readings: dict[str, float]) -> HealthResult:
    """Compute weighted sensor health; all values are clamped to physical limits."""
    penalties: dict[str, float] = {}
    sensor_scores: dict[str, float] = {}

    for sensor in SENSORS:
        if sensor.key not in readings:
            raise ValueError(f"Missing sensor reading: {sensor.key}")
        value = float(readings[sensor.key])
        if not sensor.minimum <= value <= sensor.maximum:
            raise ValueError(
                f"{sensor.label} must be between {sensor.minimum:g} "
                f"and {sensor.maximum:g} {sensor.unit}."
            )
        penalty = sensor_penalty(sensor, value)
        penalties[sensor.key] = penalty
        sensor_scores[sensor.key] = 100.0 - penalty

    score = float(
        np.dot(
            np.array([sensor_scores[sensor.key] for sensor in SENSORS], dtype=float),
            np.array([sensor.weight for sensor in SENSORS], dtype=float),
        )
    )
    score = min(max(score, 0.0), 100.0)
    return HealthResult(
        score=score,
        condition=condition_from_score(score),
        sensor_scores=sensor_scores,
        penalties=penalties,
    )


def get_sensor_spec(sensor_key: str) -> SensorSpec:
    try:
        return SENSOR_BY_KEY[sensor_key]
    except KeyError as error:
        raise ValueError(f"Unknown sensor: {sensor_key}") from error
