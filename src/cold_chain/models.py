"""Domain models used by the simulator and rule engine."""

from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True, slots=True)
class TemperatureReading:
    timestamp: datetime
    shipment_id: str
    temperature_c: float


@dataclass(frozen=True, slots=True)
class Excursion:
    shipment_id: str
    started_at: datetime
    ended_at: datetime
    direction: str
    min_temperature_c: float
    max_temperature_c: float
    reading_count: int

    @property
    def duration(self) -> timedelta:
        return self.ended_at - self.started_at

