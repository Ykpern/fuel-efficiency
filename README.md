# Fuel Efficiency Analytics

Compute consumption and distance-weighted fuel efficiency across trips.

## Overview

- Per-trip fuel metrics
- Aggregate L/100 km
- Identify high-consumption trips

## Architecture

Trip records contain measured distance and fuel consumption; aggregation is weighted by traveled distance.

The project is an independent, locally runnable engineering prototype. Its core logic is deliberately separated from the command-line demonstration to make it reusable from other Python code.

## Getting started

Requires Python 3.10+; uses the Python standard library unless otherwise noted. From the repository root:

```sh
python app.py
```

## Project layout

| File | Responsibility |
|---|---|
| `app.py` | Implementation and runnable demonstration |
| `test_app.py` | Deterministic behavior and edge-case checks |
| `README.md` | Documentation and usage |
| `.github/workflows/tests.yml` | Automated validation |

## Tests

```sh
python test_app.py
```

The tests check expected behavior against known inputs and do not require access to external services.

## Engineering considerations

Synthetic data only; fuel estimates depend on measurement accuracy.

## Extensions

Potential next steps include larger datasets, stronger validation, observability and integration tests appropriate for a production deployment.
