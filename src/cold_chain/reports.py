"""Plain-text compliance reports."""

from collections.abc import Sequence
from datetime import timedelta

from .models import TemperatureReading
from .rules import detect_excursions


def compliance_summary(
    readings: Sequence[TemperatureReading],
    *,
    lower_c: float = 2.0,
    upper_c: float = 8.0,
    minimum_minutes: float = 5,
) -> str:
    if not readings:
        return "No readings supplied."
    shipment_ids = sorted({item.shipment_id for item in readings})
    excursions = detect_excursions(
        readings,
        lower_c=lower_c,
        upper_c=upper_c,
        minimum_duration=timedelta(minutes=minimum_minutes),
    )
    temperatures = [item.temperature_c for item in readings]
    lines = [
        f"Shipment: {', '.join(shipment_ids)}",
        f"Readings: {len(readings)}",
        f"Range: {min(temperatures):.1f}°C to {max(temperatures):.1f}°C",
        f"Status: {'NON-COMPLIANT' if excursions else 'COMPLIANT'}",
        f"Excursions: {len(excursions)}",
    ]
    for index, excursion in enumerate(excursions, start=1):
        minutes = excursion.duration.total_seconds() / 60
        lines.append(
            f"  {index}. {excursion.direction.upper()} for {minutes:.0f} min "
            f"({excursion.started_at.isoformat()} to {excursion.ended_at.isoformat()})"
        )
    return "\n".join(lines)

