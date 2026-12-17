import json
from dimension import measure
for name, scan in json.load(open("data/scans.json")).items():
    r = measure(scan["points"], scan["declared_kg"])
    print(f"{name}: {r['L_cm']} x {r['W_cm']} x {r['H_cm']} cm (rotated {r['angle_deg']} deg, {r['points_used']} points)")
    flag = "UNDER-DECLARED" if r["underdeclared"] else "ok"
    print(f"   declared {r['declared_kg']} kg, volumetric {r['volumetric_kg']} kg -> charge {r['chargeable_kg']} kg  [{flag}]")
