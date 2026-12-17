"""Writes mock point clouds: a rotated pallet with floor points and noise, and a small parcel."""
import json, math, random

def box(L, W, H, angle, cx, cy, n, rng):
    a = math.radians(angle); pts = []
    for _ in range(n):
        face = rng.random()
        u, v = rng.uniform(-L/2, L/2), rng.uniform(-W/2, W/2)
        z = H if face < 0.6 else rng.uniform(0.05, H)
        if face >= 0.6:  # side faces
            if rng.random() < 0.5: u = rng.choice([-L/2, L/2])
            else: v = rng.choice([-W/2, W/2])
        x = cx + u*math.cos(a) - v*math.sin(a); y = cy + u*math.sin(a) + v*math.cos(a)
        pts.append([round(x + rng.gauss(0, .002), 4), round(y + rng.gauss(0, .002), 4), round(z + rng.gauss(0, .002), 4)])
    return pts

rng = random.Random(7)
pallet = box(1.20, 0.80, 1.45, 23, 2.0, 1.5, 900, rng)
pallet += [[rng.uniform(0, 4), rng.uniform(0, 3), rng.uniform(0, .02)] for _ in range(300)]  # floor
pallet += [[3.7, 0.2, 2.6], [0.3, 2.8, 1.9]]  # stray points (dust, a hanging strap)
parcel = box(0.40, 0.30, 0.25, 0, 1.0, 1.0, 250, rng)
json.dump({"pallet_23deg": {"declared_kg": 180, "points": pallet},
           "parcel": {"declared_kg": 6, "points": parcel}}, open("data/scans.json", "w"))
