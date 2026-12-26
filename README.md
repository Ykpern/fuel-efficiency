# Fuel Efficiency Analytics

Fuel efficiency should be weighted by the distance travelled rather than by treating every trip equally. The project compares vehicles and fleet totals against an explicit baseline.

[![Tests](https://github.com/Ykpern/fuel-efficiency/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/fuel-efficiency/actions/workflows/tests.yml)

## A fleet total can conceal a vehicle variance

The first vehicle uses five litres over 100 km and the second five over 50 km, against a baseline of six litres per 100 km. The overall excess is one litre; the positive-only excess is two litres because the first vehicle is below baseline.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core excess consumption | `1.0` | `excess_liters` |
| Positive variance in the illustrative model | `2.0` | `engineering_analysis.avoidable_liters` |
| Vehicle-level distance and baseline estimates | 2 items (see full report) | `engineering_analysis.vehicles` |

`baseline_l_per_100km` gives the comparison target; each trip specifies a vehicle, distance in km and litres.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `baseline_l_per_100km`: integer; `trips`: array (2 items; object).

## Use distance as the denominator

The analysis aggregates trip distance and fuel, then calculates litres per 100 km. The budget module groups trips by vehicle, estimates the baseline fuel requirement for that distance and reports deviations and positive excess consumption.

The weighted fleet figure is based on total fuel and distance rather than averaging trip ratios. Grouped variance shows surplus and deficit separately instead of allowing a good trip to erase a costly one.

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

## Interpretation limits

Driving conditions and vehicle characteristics are not controlled. Excess is a comparison with an assumed baseline, not a guaranteed achievable reduction.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/fuel-efficiency.git
cd fuel-efficiency
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`fuel_model.py`](fuel_model.py) | Aggregate distance-weighted usage | `analyze` |
| [`fleet_efficiency.py`](fleet_efficiency.py) | Fleet consumption report (scenario orchestration) | `base_run`, `run` |
| [`fuel_budget.py`](fuel_budget.py) | Compare against baseline | `analyze` |

## Follow-up experiment

Add a longer trip to one vehicle and check how the weighted fleet efficiency differs from a simple per-trip average.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_fuel_budget.py`](test_fuel_budget.py) checks the sample invariants, including:

```python
self.assertEqual(report['avoidable_liters'], 2)
self.assertEqual(report['vehicles'][0]['vehicle'], 'v2')
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_fuel_model.py
python test_fleet_efficiency.py
python test_server.py
python test_fuel_budget.py
python test_client.py
python test_batch_runner.py
```
