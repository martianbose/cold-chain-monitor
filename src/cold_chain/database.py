"""SQLite persistence for temperature readings."""

import sqlite3
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from .models import TemperatureReading


class ReadingRepository:
    """Store and retrieve sensor readings using a small SQLite database."""

    def __init__(self, database_path: str | Path = "cold_chain.db") -> None:
        self.database_path = str(database_path)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS temperature_readings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    shipment_id TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    temperature_c REAL NOT NULL,
                    UNIQUE (shipment_id, recorded_at)
                )
                """
            )
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS readings_shipment_time
                ON temperature_readings (shipment_id, recorded_at)
                """
            )

    def add(self, reading: TemperatureReading) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO temperature_readings
                    (shipment_id, recorded_at, temperature_c)
                VALUES (?, ?, ?)
                """,
                (
                    reading.shipment_id,
                    reading.timestamp.isoformat(),
                    reading.temperature_c,
                ),
            )
            return int(cursor.lastrowid)

    def add_many(self, readings: Iterable[TemperatureReading]) -> int:
        rows = [
            (item.shipment_id, item.timestamp.isoformat(), item.temperature_c)
            for item in readings
        ]
        with self.connect() as connection:
            connection.executemany(
                """
                INSERT INTO temperature_readings
                    (shipment_id, recorded_at, temperature_c)
                VALUES (?, ?, ?)
                """,
                rows,
            )
        return len(rows)

    def list_shipments(self) -> list[str]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT DISTINCT shipment_id
                FROM temperature_readings
                ORDER BY shipment_id
                """
            ).fetchall()
        return [str(row["shipment_id"]) for row in rows]

    def readings_for(self, shipment_id: str) -> list[TemperatureReading]:
        with self.connect() as connection:
            rows = connection.execute(
                """
                SELECT shipment_id, recorded_at, temperature_c
                FROM temperature_readings
                WHERE shipment_id = ?
                ORDER BY recorded_at
                """,
                (shipment_id,),
            ).fetchall()
        return [
            TemperatureReading(
                timestamp=datetime.fromisoformat(row["recorded_at"]),
                shipment_id=row["shipment_id"],
                temperature_c=float(row["temperature_c"]),
            )
            for row in rows
        ]
