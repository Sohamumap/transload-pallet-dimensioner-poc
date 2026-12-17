import json, math
from dimension import measure, convex_hull, min_area_rect

def square(angle):
    a = math.radians(angle)
    return [(x*math.cos(a) - y*math.sin(a), x*math.sin(a) + y*math.cos(a)) for x, y in [(0,0),(2,0),(2,1),(0,1),(1,.5)]]

def test_hull_drops_inner_point():
    assert len(convex_hull(square(0))) == 4

def test_min_rect_ignores_rotation():
    r = min_area_rect(convex_hull(square(30)))
    assert abs(r["length"] - 2) < 1e-9 and abs(r["width"] - 1) < 1e-9

def test_rotated_pallet_within_2cm():
    s = json.load(open("data/scans.json"))["pallet_23deg"]
    r = measure(s["points"], s["declared_kg"])
    assert abs(r["L_cm"] - 120) <= 2 and abs(r["W_cm"] - 80) <= 2 and abs(r["H_cm"] - 145) <= 2

def test_underdeclared_flag():
    s = json.load(open("data/scans.json"))["pallet_23deg"]
    r = measure(s["points"], s["declared_kg"])
    assert r["underdeclared"] and r["chargeable_kg"] == r["volumetric_kg"]

def test_too_few_points():
    assert measure([[0, 0, .5]] * 3)["status"].startswith("too few")
