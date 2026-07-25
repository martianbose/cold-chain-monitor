import unittest
from datetime import datetime, timedelta, timezone

from cold_chain.models import TemperatureReading
from cold_chain.rules import detect_excursions


class DetectExcursionsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.start = datetime(2026, 7, 18, 9, 0, tzinfo=timezone.utc)

    def readings(self, temperatures: list[float]) -> list[TemperatureReading]:
        return [
            TemperatureReading(self.start + timedelta(minutes=i), "SHP-001", value)
            for i, value in enumerate(temperatures)
        ]

    def test_safe_readings_have_no_excursion(self) -> None:
        self.assertEqual(detect_excursions(self.readings([2.0, 4.0, 8.0])), [])

    def test_short_violation_is_tolerated(self) -> None:
        values = [4.0, 8.5, 8.7, 8.8, 4.0]
        self.assertEqual(detect_excursions(self.readings(values)), [])

    def test_sustained_high_temperature_creates_excursion(self) -> None:
        values = [4.0] + [9.0] * 6 + [4.0]
        incidents = detect_excursions(self.readings(values))
        self.assertEqual(len(incidents), 1)
        self.assertEqual(incidents[0].direction, "high")
        self.assertEqual(incidents[0].duration, timedelta(minutes=5))

    def test_shipments_are_not_combined(self) -> None:
        first = self.readings([9.0] * 4)
        second = [
            TemperatureReading(item.timestamp, "SHP-002", item.temperature_c)
            for item in self.readings([9.0] * 4)
        ]
        self.assertEqual(detect_excursions(first + second), [])

    def test_invalid_range_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            detect_excursions([], lower_c=8, upper_c=2)


if __name__ == "__main__":
    unittest.main()

