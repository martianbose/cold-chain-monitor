"""Configurable cold-chain temperature excursion rules."""

from collections.abc import Iterable
from datetime import timedelta

from .models import Excursion, TemperatureReading


def detect_excursions(
    readings: Iterable[TemperatureReading],
    *,
    lower_c: float = 2.0,
    upper_c: float = 8.0,
    minimum_duration: timedelta = timedelta(minutes=5),
) -> list[Excursion]:
    """Return sustained out-of-range periods, grouped by shipment and direction."""
    if lower_c >= upper_c:
        raise ValueError("lower_c must be less than upper_c")
    if minimum_duration < timedelta(0):
        raise ValueError("minimum_duration cannot be negative")

    ordered = sorted(readings, key=lambda item: (item.shipment_id, item.timestamp))
    result: list[Excursion] = []
    active: list[TemperatureReading] = []
    active_key: tuple[str, str] | None = None

    def finish() -> None:
        nonlocal active, active_key
        if not active or active_key is None:
            return
        duration = active[-1].timestamp - active[0].timestamp
        if duration >= minimum_duration:
            temperatures = [item.temperature_c for item in active]
            result.append(
                Excursion(
                    shipment_id=active_key[0],
                    direction=active_key[1],
                    started_at=active[0].timestamp,
                    ended_at=active[-1].timestamp,
                    min_temperature_c=min(temperatures),
                    max_temperature_c=max(temperatures),
                    reading_count=len(active),
                )
            )
        active = []
        active_key = None

    for reading in ordered:
        direction = (
            "low"
            if reading.temperature_c < lower_c
            else "high"
            if reading.temperature_c > upper_c
            else None
        )
        key = (reading.shipment_id, direction) if direction else None
        if key != active_key:
            finish()
        if key is not None:
            active_key = key
            active.append(reading)
    finish()
    return result

