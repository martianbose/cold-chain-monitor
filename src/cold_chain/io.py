"""CSV input and output helpers."""

import csv
from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from .models import TemperatureReading


def read_csv(path: str | Path) -> list[TemperatureReading]:
    with Path(path).open(newline="", encoding="utf-8") as handle:
        rows = csv.DictReader(handle)
        required = {"timestamp", "shipment_id", "temperature_c"}
        if not required.issubset(rows.fieldnames or []):
            raise ValueError(f"CSV must contain columns: {', '.join(sorted(required))}")
        return [
            TemperatureReading(
                timestamp=datetime.fromisoformat(row["timestamp"]),
                shipment_id=row["shipment_id"],
                temperature_c=float(row["temperature_c"]),
            )
            for row in rows
        ]


def write_csv(readings: Iterable[TemperatureReading], path: str | Path) -> None:
    with Path(path).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp", "shipment_id", "temperature_c"])
        writer.writerows(
            (item.timestamp.isoformat(), item.shipment_id, item.temperature_c)
            for item in readings
        )

