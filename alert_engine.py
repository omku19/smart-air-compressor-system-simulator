"""Rule-based maintenance alerts generated from current simulated readings."""

from dataclasses import dataclass

from config import SENSORS, SensorSpec, NORMAL_SUMMARY
from health_calculator import sensor_severity


@dataclass(frozen=True)
class Alert:
    sensor: str
    severity: str
    message: str


def _is_high(sensor: SensorSpec, value: float) -> bool:
    return value > sensor.normal_max


def _message(sensor: SensorSpec, value: float, severity: str) -> str:
    high = _is_high(sensor, value)
    critical_prefix = "Critical " if severity == "critical" else ""

    if sensor.key == "temperature":
        if high:
            return (
                f"{critical_prefix}temperature is above the normal operating range. "
                "Check cooling performance."
            )
        return "Temperature is below the configured operating range. Verify startup conditions."
    if sensor.key == "vibration":
        if severity == "critical":
            return "High vibration detected. Immediate mechanical inspection is recommended."
        return "Excessive vibration detected. Possible mechanical imbalance."
    if sensor.key == "pressure":
        if high:
            return "Pressure is above the configured operating range. Check the regulator."
        return "Pressure below the expected operating range. Inspect for leaks or restriction."
    if sensor.key == "current":
        if high:
            return "Electrical overload detected. Inspect motor load and supply."
        return "Current is below the configured operating range. Check motor load and supply."
    if sensor.key == "rpm":
        if high:
            return "Compressor speed is above the configured range. Check the drive controller."
        return "Compressor speed is below the configured range. Check drive and load conditions."
    return f"{sensor.label} is outside its configured operating range."


def generate_alerts(readings: dict[str, float]) -> list[Alert]:
    alerts: list[Alert] = []
    for sensor in SENSORS:
        severity = sensor_severity(sensor, float(readings[sensor.key]))
        if severity != "normal":
            alerts.append(
                Alert(
                    sensor=sensor.key,
                    severity=severity,
                    message=_message(sensor, readings[sensor.key], severity),
                )
            )
    return sorted(
        alerts,
        key=lambda alert: (
            alert.severity != "critical",
            -next(s.weight for s in SENSORS if s.key == alert.sensor),
        ),
    )


def machine_status(score: float, alerts: list[Alert]) -> str:
    if score < 50 or any(alert.severity == "critical" for alert in alerts):
        return "CRITICAL"
    if score < 80 or alerts:
        return "WARNING"
    return "RUNNING"


def system_summary(alerts: list[Alert]) -> str:
    if not alerts:
        return NORMAL_SUMMARY
    critical_count = sum(alert.severity == "critical" for alert in alerts)
    if critical_count:
        return (
            f"{critical_count} critical condition(s) detected. "
            "Review the priority alerts before continuing operation."
        )
    return (
        f"{len(alerts)} parameter(s) require attention. "
        "Review the alerts and monitor the compressor."
    )
