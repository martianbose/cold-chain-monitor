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
- Store readings persistently in SQLite
- Submit and retrieve readings through a FastAPI web API
- Explore the API interactively in a browser
- Verify the core logic with automated tests

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[test]"
cold-chain simulate --scenario cooling-failure --minutes 30
cold-chain analyze data/sample_readings.csv
```

Start the API:

```bash
cold-chain serve
```

Then open <http://127.0.0.1:8000/docs> for an interactive interface. The API
stores readings in `cold_chain.db` by default.

## Public deployment

The included `render.yaml` can deploy the API as a public Render web service.
After connecting this GitHub repository to Render, use **New → Blueprint** and
select the repository. Render will build and start the service automatically.

The free service is suitable for a portfolio demonstration, but its SQLite
database is temporary and may reset when the service restarts. Use managed
PostgreSQL or a paid persistent disk before storing important data.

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

1. Live dashboard and historical charts
2. Alerts, user accounts, and multi-shipment support
3. Anomaly detection and predictive maintenance
4. Containerized cloud deployment and device integration

This is a portfolio-grade prototype, not a certified regulatory system.
