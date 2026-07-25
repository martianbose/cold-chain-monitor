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

## Next architecture milestone

```text
sensor simulator -> FastAPI -> SQLite/PostgreSQL -> rule engine -> dashboard
```

Later milestones can replace the simulator with MQTT-connected hardware and
add alerting, authentication, time-series storage, and ML-based anomaly
detection without rewriting the core domain model.

