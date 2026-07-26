import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from cold_chain.api import app, default_repository
from cold_chain.database import ReadingRepository


class ApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        repository = ReadingRepository(Path(self.temporary_directory.name) / "api.db")
        repository.initialize()
        app.dependency_overrides[default_repository] = lambda: repository
        self.client = TestClient(app)

    def tearDown(self) -> None:
        app.dependency_overrides.clear()
        self.temporary_directory.cleanup()

    def add_reading(self, minute: int, temperature: float) -> None:
        response = self.client.post(
            "/readings",
            json={
                "shipment_id": "SHP-API",
                "timestamp": f"2026-07-18T09:{minute:02d}:00Z",
                "temperature_c": temperature,
            },
        )
        self.assertEqual(response.status_code, 201)

    def test_health(self) -> None:
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_root_describes_service(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Cold Chain Control", response.text)

    def test_demo_scenario_creates_shipment(self) -> None:
        response = self.client.post("/demo/cooling-failure")
        self.assertEqual(response.status_code, 201)
        shipment_id = response.json()["shipment_id"]
        report = self.client.get(f"/shipments/{shipment_id}/compliance").json()
        self.assertFalse(report["compliant"])
        self.assertEqual(report["reading_count"], 30)

    def test_ingest_list_and_report_excursion(self) -> None:
        for minute in range(6):
            self.add_reading(minute, 9.0)

        shipments = self.client.get("/shipments")
        self.assertEqual(shipments.json(), {"shipments": ["SHP-API"]})

        report = self.client.get("/shipments/SHP-API/compliance")
        self.assertEqual(report.status_code, 200)
        payload = report.json()
        self.assertFalse(payload["compliant"])
        self.assertEqual(payload["reading_count"], 6)
        self.assertEqual(len(payload["excursions"]), 1)

    def test_duplicate_reading_is_rejected(self) -> None:
        self.add_reading(0, 4.0)
        duplicate = self.client.post(
            "/readings",
            json={
                "shipment_id": "SHP-API",
                "timestamp": "2026-07-18T09:00:00Z",
                "temperature_c": 5.0,
            },
        )
        self.assertEqual(duplicate.status_code, 409)

    def test_missing_shipment_returns_not_found(self) -> None:
        response = self.client.get("/shipments/UNKNOWN/readings")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
