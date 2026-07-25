# Cold Chain Monitor

A small, testable Python application that simulates refrigerated-shipment
temperature readings and detects sustained temperature excursions.

## Why it matters

Food, medicines, vaccines, and laboratory samples can be damaged when they
remain outside their permitted temperature range. This project turns a stream
of sensor readings into clear incidents that an operator can investigate.

## Current milestone

- Simulate normal, door-open, and cooling-failure scenarios
- Load readings from CSV
- Detect sustained high or low temperature excursions
- Summarize shipment compliance from the command line
- Verify the core logic with automated tests

## Quick start

Requires Python 3.11 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
cold-chain simulate --scenario cooling-failure --minutes 30
cold-chain analyze data/sample_readings.csv
```

Run the tests:

```bash
python -m unittest discover -s tests -v
```

## Detection rule

The default safe range is 2–8°C. An incident is created when consecutive
out-of-range readings span at least five minutes. The rule is configurable
from the command line.

## Example

```text
Shipment: SHP-001
Readings: 12
Range: 4.1°C to 10.2°C
Status: NON-COMPLIANT
Excursions: 1
```

## Repository map

```text
src/cold_chain/     application code
tests/              automated tests
data/               safe demonstration data
docs/               design and roadmap
.github/workflows/  continuous integration
```

## Roadmap

1. SQLite persistence and a FastAPI ingestion API
2. Live dashboard and historical charts
3. Alerts, user accounts, and multi-shipment support
4. Anomaly detection and predictive maintenance
5. Containerized cloud deployment and device integration

This is a portfolio-grade prototype, not a certified regulatory system.

