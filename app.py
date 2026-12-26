def analyze(trips):
    trips = list(trips)
    if any((t['km'] <= 0 or t['liters'] < 0 for t in trips)):
        raise ValueError('Invalid trip')
    total_km = sum((t['km'] for t in trips))
    fuel = sum((t['liters'] for t in trips))
    return {'total_km': total_km, 'liters': fuel, 'l_per_100km': round(100 * fuel / total_km, 2) if total_km else None, 'trips': [{'id': t['id'], 'l_per_100km': round(100 * t['liters'] / t['km'], 2)} for t in trips]}
if __name__ == '__main__':
    print(analyze([{'id': 'a', 'km': 100, 'liters': 6}, {'id': 'b', 'km': 40, 'liters': 4}]))
