"""Compare fleets and vehicles using distance-weighted efficiency, identify high-consumption trips, and quantify fuel consumption versus a configured baseline."""
from collections import defaultdict
from fuel_model import analyze

def base_run(data):
    groups = defaultdict(list)
    trips = data['trips']
    for t in trips:
        groups[t['vehicle']].append(t)
    fleet = analyze(trips)
    baseline = data['baseline_l_per_100km']
    if baseline <= 0:
        raise ValueError('Positive baseline')
    return {'fleet': fleet, 'vehicles': {k: analyze(v) for k, v in sorted(groups.items())}, 'excess_liters': round(fleet['liters'] - fleet['total_km'] * baseline / 100, 2), 'above_baseline': [t['id'] for t in fleet['trips'] if t['l_per_100km'] > baseline]}


from fuel_budget import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
