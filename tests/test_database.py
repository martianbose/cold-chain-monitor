import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from cold_chain.database import ReadingRepository
from cold_chain.models import TemperatureReading


class ReadingRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = Path(self.temporary_directory.name) / "test.db"
        self.repository = ReadingRepository(database_path)
        self.repository.initialize()
        self.start = datetime(2026, 7, 18, 9, 0, tzinfo=timezone.utc)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_round_trip_and_shipment_listing(self) -> None:
        reading = TemperatureReading(self.start, "SHP-001", 4.2)
        row_id = self.repository.add(reading)
        self.assertGreater(row_id, 0)
        self.assertEqual(self.repository.list_shipments(), ["SHP-001"])
        self.assertEqual(self.repository.readings_for("SHP-001"), [reading])

    def test_readings_are_returned_in_timestamp_order(self) -> None:
        readings = [
            TemperatureReading(self.start + timedelta(minutes=1), "SHP-001", 4.5),
            TemperatureReading(self.start, "SHP-001", 4.2),
        ]
        self.repository.add_many(readings)
        stored = self.repository.readings_for("SHP-001")
        self.assertEqual([item.temperature_c for item in stored], [4.2, 4.5])


if __name__ == "__main__":
    unittest.main()

