from fuel_model import analyze
a = analyze([{'id': 'a', 'km': 100, 'liters': 5}, {'id': 'b', 'km': 50, 'liters': 5}])
assert a['l_per_100km'] == 6.67 and a['trips'][1]['l_per_100km'] == 10
print('Fuel analytics tests passed')
