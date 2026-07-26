"""FastAPI application for cold-chain sensor ingestion and reporting."""

import os
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .database import ReadingRepository
from .models import TemperatureReading
from .rules import detect_excursions
from .simulator import simulate


class ReadingInput(BaseModel):
    shipment_id: str = Field(min_length=1, max_length=100)
    timestamp: datetime
    temperature_c: float = Field(ge=-100, le=100)


class ReadingOutput(ReadingInput):
    pass


class ExcursionOutput(BaseModel):
    direction: str
    started_at: datetime
    ended_at: datetime
    duration_minutes: float
    min_temperature_c: float
    max_temperature_c: float


class ComplianceOutput(BaseModel):
    shipment_id: str
    reading_count: int
    compliant: bool
    excursions: list[ExcursionOutput]


def default_repository() -> ReadingRepository:
    path = Path(os.environ.get("COLD_CHAIN_DB", "cold_chain.db"))
    repository = ReadingRepository(path)
    repository.initialize()
    return repository


@asynccontextmanager
async def lifespan(_: FastAPI):
    default_repository().initialize()
    yield


app = FastAPI(
    title="Cold Chain Monitor API",
    version="0.2.0",
    description="Ingest refrigerated-shipment readings and evaluate compliance.",
    lifespan=lifespan,
)
web_directory = Path(__file__).with_name("web")
app.mount("/assets", StaticFiles(directory=web_directory), name="assets")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", response_class=FileResponse)
def root() -> FileResponse:
    return FileResponse(web_directory / "index.html")


@app.post("/demo/{scenario}", status_code=status.HTTP_201_CREATED)
def create_demo(
    scenario: str,
    repository: ReadingRepository = Depends(default_repository),
) -> dict[str, object]:
    if scenario not in {"normal", "door-open", "cooling-failure"}:
        raise HTTPException(status_code=422, detail="Unsupported demo scenario.")
    identifier = datetime.now(timezone.utc).strftime("%H%M%S")
    shipment_id = f"DEMO-{scenario.upper()}-{identifier}"
    readings = simulate(
        shipment_id=shipment_id,
        minutes=30,
        scenario=scenario,
        start=datetime.now(timezone.utc).replace(second=0, microsecond=0),
    )
    repository.add_many(readings)
    return {
        "shipment_id": shipment_id,
        "scenario": scenario,
        "readings_created": len(readings),
    }


@app.post(
    "/readings",
    response_model=ReadingOutput,
    status_code=status.HTTP_201_CREATED,
)
def create_reading(
    payload: ReadingInput,
    repository: ReadingRepository = Depends(default_repository),
) -> ReadingOutput:
    reading = TemperatureReading(
        timestamp=payload.timestamp,
        shipment_id=payload.shipment_id,
        temperature_c=payload.temperature_c,
    )
    try:
        repository.add(reading)
    except sqlite3.IntegrityError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A reading already exists for this shipment and timestamp.",
        ) from error
    return ReadingOutput(**payload.model_dump())


@app.get("/shipments")
def list_shipments(
    repository: ReadingRepository = Depends(default_repository),
) -> dict[str, list[str]]:
    return {"shipments": repository.list_shipments()}


@app.get("/shipments/{shipment_id}/readings", response_model=list[ReadingOutput])
def shipment_readings(
    shipment_id: str,
    repository: ReadingRepository = Depends(default_repository),
) -> list[ReadingOutput]:
    readings = repository.readings_for(shipment_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Shipment not found.")
    return [
        ReadingOutput(
            shipment_id=item.shipment_id,
            timestamp=item.timestamp,
            temperature_c=item.temperature_c,
        )
        for item in readings
    ]


@app.get(
    "/shipments/{shipment_id}/compliance",
    response_model=ComplianceOutput,
)
def shipment_compliance(
    shipment_id: str,
    lower_c: float = Query(default=2.0),
    upper_c: float = Query(default=8.0),
    minimum_minutes: float = Query(default=5.0, ge=0),
    repository: ReadingRepository = Depends(default_repository),
) -> ComplianceOutput:
    readings = repository.readings_for(shipment_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Shipment not found.")
    try:
        excursions = detect_excursions(
            readings,
            lower_c=lower_c,
            upper_c=upper_c,
            minimum_duration=timedelta(minutes=minimum_minutes),
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    return ComplianceOutput(
        shipment_id=shipment_id,
        reading_count=len(readings),
        compliant=not excursions,
        excursions=[
            ExcursionOutput(
                direction=item.direction,
                started_at=item.started_at,
                ended_at=item.ended_at,
                duration_minutes=item.duration.total_seconds() / 60,
                min_temperature_c=item.min_temperature_c,
                max_temperature_c=item.max_temperature_c,
            )
            for item in excursions
        ],
    )
