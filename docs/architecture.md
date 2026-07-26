# Architecture

## Current data flow

```text
simulator or CSV
       |
       v
TemperatureReading models
       |
       v
configurable rule engine
       |
       v
compliance summary
```

The domain logic is independent of storage and presentation. This keeps it
straightforward to test and allows a future API, database, or dashboard to call
the same rule engine.

## Key decision

An excursion is a consecutive run of readings belonging to the same shipment
and the same direction (high or low). Its elapsed time must meet the configured
minimum duration. Values exactly on the lower or upper boundary are safe.

## Current API architecture

```text
sensor or API client -> FastAPI -> SQLite -> rule engine -> JSON response
```

SQLite provides simple local persistence while the repository class keeps
storage concerns separate from the API and rule engine. PostgreSQL can replace
it later without changing the public endpoints.

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Service health check |
| `POST` | `/readings` | Store one sensor reading |
| `GET` | `/shipments` | List known shipment identifiers |
| `GET` | `/shipments/{id}/readings` | Retrieve a shipment timeline |
| `GET` | `/shipments/{id}/compliance` | Detect sustained excursions |

Later milestones can replace the simulator with MQTT-connected hardware and
add a dashboard, alerting, authentication, time-series storage, and ML-based
anomaly detection without rewriting the core domain model.

## Deployment

`render.yaml` defines a public Python web service with `/health` as its health
check. Render supplies the public HTTPS address and runtime port. The process
listens on all container interfaces so clients can reach it through Render's
network.

SQLite remains appropriate for a local prototype. The free hosted demo uses
temporary storage, so a managed PostgreSQL database is the next step for
durable, multi-instance operation.
