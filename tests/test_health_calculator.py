import random
import unittest

from alert_engine import generate_alerts, machine_status
from config import DEFAULT_READINGS, PRESETS, SENSORS
from health_calculator import calculate_health
from sensor_simulator import next_readings


class HealthCalculatorTests(unittest.TestCase):
    def test_default_readings_are_healthy_and_have_no_alerts(self):
        result = calculate_health(DEFAULT_READINGS)

        self.assertEqual(result.score, 100.0)
        self.assertEqual(result.condition, "GOOD")
        self.assertEqual(generate_alerts(DEFAULT_READINGS), [])

    def test_worsening_temperature_lowers_health_and_adds_warning(self):
        normal = calculate_health(DEFAULT_READINGS)
        hot_readings = {**DEFAULT_READINGS, "temperature": 99}
        hot = calculate_health(hot_readings)

        self.assertLess(hot.score, normal.score)
        self.assertTrue(any(alert.sensor == "temperature" for alert in generate_alerts(hot_readings)))
        self.assertEqual(hot.condition, "NEEDS ATTENTION")

    def test_critical_preset_scores_bad_and_marks_machine_critical(self):
        readings = PRESETS["Critical machine condition"]
        result = calculate_health(readings)
        alerts = generate_alerts(readings)

        self.assertEqual(result.condition, "BAD")
        self.assertEqual(machine_status(result.score, alerts), "CRITICAL")

    def test_invalid_physical_reading_is_rejected(self):
        with self.assertRaises(ValueError):
            calculate_health({**DEFAULT_READINGS, "temperature": 121})

    def test_automatic_readings_stay_inside_physical_limits(self):
        readings = {sensor.key: sensor.maximum for sensor in SENSORS}
        updated = next_readings(readings, random.Random(12))

        for sensor in SENSORS:
            self.assertGreaterEqual(updated[sensor.key], sensor.minimum)
            self.assertLessEqual(updated[sensor.key], sensor.maximum)


if __name__ == "__main__":
    unittest.main()
