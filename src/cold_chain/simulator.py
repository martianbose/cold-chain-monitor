"""Deterministic sensor simulator for demonstration and testing."""

import random
from datetime import datetime, timedelta, timezone

from .models import TemperatureReading


def simulate(
    *,
    shipment_id: str = "SHP-DEMO",
    minutes: int = 30,
    scenario: str = "normal",
    seed: int = 42,
    start: datetime | None = None,
) -> list[TemperatureReading]:
    if minutes < 1:
        raise ValueError("minutes must be at least 1")
    if scenario not in {"normal", "door-open", "cooling-failure"}:
        raise ValueError(f"unsupported scenario: {scenario}")

    rng = random.Random(seed)
    started_at = start or datetime.now(timezone.utc).replace(second=0, microsecond=0)
    readings: list[TemperatureReading] = []

    for minute in range(minutes):
        if scenario == "normal":
            baseline = 4.5
        elif scenario == "door-open":
            midpoint = minutes // 2
            baseline = 9.2 if midpoint <= minute < midpoint + 7 else 4.5
        else:
            failure_start = minutes // 3
            baseline = 4.5 + max(0, minute - failure_start) * 0.42

        readings.append(
            TemperatureReading(
                timestamp=started_at + timedelta(minutes=minute),
                shipment_id=shipment_id,
                temperature_c=round(baseline + rng.uniform(-0.18, 0.18), 2),
            )
        )
    return readings

