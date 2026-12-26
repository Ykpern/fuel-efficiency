"""Distance-weighted fuel performance and excess consumption estimate."""

from collections import defaultdict

def analyze(data):
    baseline=data["baseline_l_per_100km"]
    grouped=defaultdict(lambda:[0.0,0.0])
    for trip in data["trips"]:
        if trip["km"]<=0 or trip["liters"]<0: raise ValueError("Invalid trip")
        group=grouped[trip["vehicle"]]
        group[0]+=trip["km"]; group[1]+=trip["liters"]
    rows=[]
    for name,(km,liters) in grouped.items():
        expected=km*baseline/100
        rows.append({"vehicle":name,"distance_km":km,"liters":liters,"expected_liters":expected,
                     "variance_liters":round(liters-expected,3),"l_per_100km":round(100*liters/km,3)})
    rows.sort(key=lambda r:-r["variance_liters"])
    return {"vehicles":rows,"avoidable_liters":round(sum(max(0,x["variance_liters"]) for x in rows),3)}
