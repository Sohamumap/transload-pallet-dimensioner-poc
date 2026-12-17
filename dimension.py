"""Measure a pallet or parcel from a depth-camera point cloud.

1. Remove the floor: points within a few cm of the floor plane (z=0 after calibration) are dropped.
2. Remove outliers: points whose nearest neighbours are far away (forklift tines, dust) are dropped.
3. Height: a high percentile of z, not the max, so one stray point doesn't add 20 cm.
4. Footprint: convex hull of the remaining x,y points, then the minimum-area enclosing rectangle
   (rotating calipers), so a pallet that sits at an angle to the camera is measured correctly.
5. Volumetric weight: L x W x H / divisor, compared with the declared weight to flag the chargeable one."""
import math


def remove_floor(points, floor_tol=0.03):
    return [p for p in points if p[2] > floor_tol]


def remove_outliers(points, radius=0.15, min_neighbours=3):
    keep = []
    for i, p in enumerate(points):
        n = 0
        for j, q in enumerate(points):
            if i != j and (p[0]-q[0])**2 + (p[1]-q[1])**2 + (p[2]-q[2])**2 <= radius**2:
                n += 1
                if n >= min_neighbours:
                    break
        if n >= min_neighbours:
            keep.append(p)
    return keep


def convex_hull(pts):
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts
    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def min_area_rect(hull):
    """Try each hull edge direction; the smallest box aligned to one of them is the minimum."""
    best = None
    for i in range(len(hull)):
        x1, y1 = hull[i]; x2, y2 = hull[(i+1) % len(hull)]
        ang = math.atan2(y2-y1, x2-x1)
        c, s = math.cos(-ang), math.sin(-ang)
        xs = [x*c - y*s for x, y in hull]; ys = [x*s + y*c for x, y in hull]
        w, h = max(xs)-min(xs), max(ys)-min(ys)
        if best is None or w*h < best[0]:
            a = math.degrees(ang) % 90
            best = (w*h, max(w, h), min(w, h), a if a <= 45 else a - 90)
    return {"length": best[1], "width": best[2], "angle_deg": best[3]}


def percentile(vals, q):
    s = sorted(vals)
    k = (len(s)-1) * q
    lo = int(k); hi = min(lo+1, len(s)-1)
    return s[lo] + (s[hi]-s[lo]) * (k-lo)


def measure(points, declared_kg=None, divisor=6000):
    pts = remove_outliers(remove_floor(points))
    if len(pts) < 10:
        return {"status": "too few points, rescan"}
    rect = min_area_rect(convex_hull([(p[0], p[1]) for p in pts]))
    height = percentile([p[2] for p in pts], 0.98)
    L, W, H = (round(v*100, 1) for v in (rect["length"], rect["width"], height))
    vol_kg = round(L*W*H / divisor, 1)
    out = {"status": "ok", "L_cm": L, "W_cm": W, "H_cm": H, "angle_deg": round(rect["angle_deg"], 1),
           "points_used": len(pts), "volumetric_kg": vol_kg}
    if declared_kg is not None:
        out["declared_kg"] = declared_kg
        out["chargeable_kg"] = max(vol_kg, declared_kg)
        out["underdeclared"] = vol_kg > declared_kg * 1.1
    return out
