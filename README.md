# Pallet and parcel dimensioner from camera point clouds

**An independent proof of concept for Transload, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Transload. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Transload uses the cameras a warehouse already has to measure pallets and parcels in 3D.

## The problem I think you face

A dimension is only billable if it's right, and real scans are messy: the floor is in the cloud, forklift tines and dust add stray points, and pallets rarely sit square to the camera. A plain bounding box of a pallet turned 23 degrees overstates its footprint by a lot, and one stray point can add 20 cm of height. Then the number has to turn into money: volumetric weight against what the shipper declared.

## What this proof of concept does

- Drops floor points and isolated outliers before measuring.
- Measures height at the 98th percentile, so one stray point doesn't change it.
- Finds the minimum-area rectangle around the convex hull, so rotated pallets measure correctly.
- Works out volumetric weight and flags shipments declared more than 10% under it.

## How it works

```mermaid
flowchart TD
    S[Depth scan point cloud] --> F[Remove floor points]
    F --> O[Remove isolated outliers]
    O --> N{At least 10 points?}
    N -->|no| R[Ask for a rescan]
    N -->|yes| H[Convex hull of x,y]
    H --> M[Minimum-area rectangle: L, W, angle]
    O --> Z[Height = 98th percentile of z]
    M --> V[Volumetric kg = L x W x H / 6000]
    Z --> V
    V --> C{More than 10% over declared?}
    C -->|yes| U[Flag under-declared, charge volumetric]
    C -->|no| K[Charge the higher of the two]
```

## Architecture

```mermaid
flowchart LR
    CAM[Existing warehouse cameras] --> PC[Depth / point cloud]
    PC --> DIM[dimension.measure]
    WMS[(Declared weights from WMS)] --> DIM
    DIM --> BILL[Billing / rate shopping]
    DIM --> AUD[(Audit record per scan)]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (5 passed)
```

## Demo output

```text
pallet_23deg: 121.1 x 80.8 x 145.4 cm (rotated 22.9 deg, 845 points)
   declared 180 kg, volumetric 237.1 kg -> charge 237.1 kg  [UNDER-DECLARED]
parcel: 40.7 x 30.8 x 25.3 cm (rotated -0.4 deg, 250 points)
   declared 6 kg, volumetric 5.3 kg -> charge 6 kg  [ok]
```

## What's in the repo

| File | What it does |
|---|---|
| `dimension.py` | Floor and outlier removal, hull, min-area rectangle, volumetric weight |
| `data/make_scans.py` | Generates a rotated pallet with floor and noise, and a parcel |
| `demo.py` | Measures both scans and flags under-declared weight |
| `tests/` | Geometry, accuracy within 2 cm and edge cases |

## What I inferred, and the limits

I inferred this from Transload's public description of measuring freight in 3D with existing cameras. I don't know your camera calibration or how your clouds look; the scans here are generated, the 6000 divisor is a common courier default, and real pallets with overhang would need more than a box fit.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
