"""Bounded stochastic sensor variation for the automatic simulation mode."""

import random

from config import SENSORS


def next_readings(
    readings: dict[str, float],
    rng: random.Random | None = None,
) -> dict[str, float]:
    """Advance each reading with small noise and a pull toward its nominal value."""
    generator = rng or random
    updated: dict[str, float] = {}
    for sensor in SENSORS:
        current = float(readings[sensor.key])
        mean_reversion = (sensor.default - current) * 0.04
        noise = generator.gauss(0.0, sensor.variation)
        candidate = min(
            max(current + mean_reversion + noise, sensor.minimum),
            sensor.maximum,
        )
        increments = round((candidate - sensor.minimum) / sensor.step)
        updated[sensor.key] = round(
            min(
                max(sensor.minimum + increments * sensor.step, sensor.minimum),
                sensor.maximum,
            ),
            sensor.decimals,
        )
    return updated
