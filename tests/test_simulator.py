import unittest
from datetime import datetime, timezone

from cold_chain.simulator import simulate


class SimulatorTests(unittest.TestCase):
    def test_is_repeatable_with_seed(self) -> None:
        start = datetime(2026, 7, 18, tzinfo=timezone.utc)
        first = simulate(minutes=10, seed=7, start=start)
        second = simulate(minutes=10, seed=7, start=start)
        self.assertEqual(first, second)

    def test_normal_scenario_stays_in_range(self) -> None:
        readings = simulate(minutes=60)
        self.assertTrue(all(2 <= item.temperature_c <= 8 for item in readings))

    def test_cooling_failure_eventually_exceeds_limit(self) -> None:
        readings = simulate(minutes=30, scenario="cooling-failure")
        self.assertGreater(readings[-1].temperature_c, 8)

    def test_invalid_duration_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate(minutes=0)


if __name__ == "__main__":
    unittest.main()

