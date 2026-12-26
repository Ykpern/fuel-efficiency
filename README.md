# Fuel Efficiency Analytics

[![Tests](https://github.com/Ykpern/fuel-efficiency/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/fuel-efficiency/actions/workflows/tests.yml)

Fuel efficiency should be weighted by the distance travelled rather than by treating every trip equally. The project compares vehicles and fleet totals against an explicit baseline.

## How it works

The analysis aggregates trip distance and fuel, then calculates litres per 100 km. The budget module groups trips by vehicle, estimates the baseline fuel requirement for that distance and reports deviations and positive excess consumption.

### Vehicle fuel variance

The budget analysis groups by vehicle and uses total distance as the denominator; positive per-vehicle variances form the illustrative excess estimate.

```mermaid
flowchart LR
    A["Trip records and baseline"] --> B{"Valid distance and fuel?"}
    B -->|No| X["Reject invalid trip"]
    B -->|Yes| C["Accumulate kilometres and litres by vehicle"]
    C --> D["Compute litres per 100 km"]
    C --> E["Expected litres from baseline"]
    E --> F["Actual minus expected litres"]
    D --> G["Vehicle efficiency row"]
    F --> G
    G --> H["Rank rows by fuel variance"]
    F --> I["Sum positive variances"]
    H --> J["Fleet comparison"]
    I --> J
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/fuel-efficiency.git
cd fuel-efficiency
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`baseline_l_per_100km` gives the comparison target; each trip specifies a vehicle, distance in km and litres.

| Field | Shape in the fixture |
| --- | --- |
| `baseline_l_per_100km` | integer |
| `trips` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "baseline_l_per_100km": 6,
  "trips": [
    {
      "id": "a",
      "vehicle": "v1",
      "km": 100,
      "liters": 5
    },
    {
      "id": "b",
      "vehicle": "v2",
      "km": 50,
      "liters": 5
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `excess_liters` | Core excess consumption | `1.0` |
| `engineering_analysis.avoidable_liters` | Positive variance in the illustrative model | `2.0` |
| `engineering_analysis.vehicles` | Vehicle-level distance and baseline estimates | 2 items (see full report) |

The `engineering_analysis` section comes from `fuel_budget.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add a longer trip to one vehicle and check how the weighted fleet efficiency differs from a simple per-trip average.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`fuel_model.py`](fuel_model.py) | Aggregate distance-weighted usage. |
| [`fleet_efficiency.py`](fleet_efficiency.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`fuel_budget.py`](fuel_budget.py) | Compare against baseline. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `fuel_budget.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_fuel_budget.py`](test_fuel_budget.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['avoidable_liters'], 2)
self.assertEqual(report['vehicles'][0]['vehicle'], 'v2')
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_fuel_model.py
python test_fleet_efficiency.py
python test_server.py
python test_fuel_budget.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Driving conditions and vehicle characteristics are not controlled. Excess is a comparison with an assumed baseline, not a guaranteed achievable reduction.
