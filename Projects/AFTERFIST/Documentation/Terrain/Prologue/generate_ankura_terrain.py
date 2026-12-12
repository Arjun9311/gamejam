#!/usr/bin/env python3
"""
ANKURA — The Last Seed of Eternity (AFTERFIST)
Phase D & E: Procedural Prologue Terrain, Erosion, Masks & Previews Generator

Generates an isolated, playable 1,000 m x 1,000 m Prologue prototype terrain
at Unreal Engine 5.9 Landscape-recommended resolution (1009 x 1009, 16-bit PNG,
exact 150.0 m elevation range) using deterministic fixed-seed procedural synthesis,
organic non-boxy interlocking mountain ridges, particle hydraulic erosion,
thermal talus weathering, canonical POI terrace grading, and an organic winding
walkable pilgrim trail.

Canonical Story Sequence Preserved (Prologue — The Death of Creation):
  1. Aaranya's Playable Spawn       (SW sheltered clearing, vista toward shrine)
  2. Ruined Shrine                  (Ancient stepped stone shrine on valley terrace)
  3. Injured Bird                   (Mossy apron directly beside the Ruined Shrine)
  4. Buried Seed                    (Buried directly beneath/beside the Injured Bird)
  5. Golden Seed Awakening          (Sacred amphitheater meadow overlooking valley)
  6. Checkpoint                     (Mid-pass lantern cairn overlooking shrine & pass)
  7. Forgotten Village Exit         (NNE mountain-pass saddle -> Chapter 01)

Outputs (written exclusively to Documentation/Terrain/Prologue/):
  - ANKURA_Prologue_Heightmap_16bit.png
  - ANKURA_Prologue_SlopeMask.png
  - ANKURA_Prologue_ForestMask.png
  - ANKURA_Prologue_RockMask.png
  - ANKURA_Prologue_GrassMask.png
  - ANKURA_Prologue_PathMask.png
  - ANKURA_Prologue_PlanningMap.png
  - ANKURA_Prologue_TerrainPreview.png

Deterministic Seed: 20260401
Dependencies: numpy, scipy, pillow, matplotlib
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.interpolate import CubicSpline
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Circle, FancyBboxPatch
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

# ==============================================================================
# CONFIGURATION & CANONICAL SPECIFICATIONS
# ==============================================================================
SEED = 20260401
RES = 1009                              # Unreal exact size: 16x16x63 + 1 = 1009
WORLD_SIZE_M = 1000.0                   # 1,000 m x 1,000 m playable prototype
ELEV_RANGE_M = 150.0                    # Exact 150.0 m elevation range (0..150 m)
CELL_SIZE_M = WORLD_SIZE_M / (RES - 1)  # 0.99206349 m per heightmap pixel

OUT_DIR = Path(__file__).resolve().parent

# Canonical Prologue POIs in strict story order:
# (id, label, x_m, y_m, target_elev_m, flat_radius_m, blend_radius_m, notes)
POIS = [
    ("P1", "Aaranya's Playable Spawn", 205.0, 225.0, 48.0, 18.0, 56.0,
     "Sheltered SW clearing framed by charred ridges; vista toward Shrine"),
    ("P2", "Ruined Shrine",            365.0, 395.0, 46.5, 22.0, 58.0,
     "Ancient stepped stone shrine overlooking the mossy valley creek"),
    ("P3", "Injured Bird",             402.0, 412.0, 46.0, 12.0, 34.0,
     "Mossy apron directly beside the Ruined Shrine where Aaranya binds the wing"),
    ("P4", "Buried Seed",              415.0, 418.0, 46.0, 10.0, 28.0,
     "Buried directly beneath the dying bird; awakened by Aaranya's blood"),
    ("P5", "Golden Seed Awakening",    545.0, 468.0, 44.5, 26.0, 64.0,
     "Broad sacred amphitheater meadow; golden ripple & bird flight"),
    ("P6", "Checkpoint",               645.0, 668.0, 58.0, 18.0, 56.0,
     "Mid-pass lantern cairn overlooking both the shrine valley & northern pass"),
    ("P7", "Forgotten Village Exit",   788.0, 868.0, 72.0, 24.0, 72.0,
     "NNE mountain-pass saddle leading directly onto the Chapter 01 road"),
]

# Organic S-curved winding pilgrim trail linking P1 -> P2 -> P3 -> P4 -> P5 -> P6 -> P7
PATH_WAYPOINTS = [
    (182.0, 200.0, 5.5),
    (205.0, 225.0, 7.5),   # P1 Spawn
    (272.0, 250.0, 5.8),   # Curves around SW rocky bluff
    (328.0, 300.0, 5.8),
    (348.0, 360.0, 6.2),
    (365.0, 395.0, 8.2),   # P2 Ruined Shrine
    (402.0, 412.0, 7.2),   # P3 Injured Bird
    (415.0, 418.0, 7.2),   # P4 Buried Seed
    (478.0, 435.0, 6.4),
    (545.0, 468.0, 9.0),   # P5 Golden Seed Awakening
    (595.0, 535.0, 6.0),   # Winds east around central wooded spur
    (612.0, 608.0, 6.0),
    (645.0, 668.0, 7.8),   # P6 Checkpoint
    (702.0, 725.0, 6.0),   # Climbs gently around northern shoulder
    (752.0, 795.0, 6.4),
    (788.0, 868.0, 8.8),   # P7 Forgotten Village Exit
    (832.0, 945.0, 9.2),   # Continuation toward Ch.01 Forgotten Village
]

# Natural meandering valley stream: emerges from NW spring hollow, curves smoothly
# along the northern-west flank below the Shrine spur and drains out SE cleft
# (never cuts awkwardly across the main P1->P2 climb; stays cleanly to the SE valley floor!)
STREAM_WAYPOINTS = [
    (220.0, 735.0, 4.5),   # NW highland spring hollow
    (245.0, 615.0, 5.5),
    (268.0, 515.0, 6.2),
    (278.0, 425.0, 6.8),   # Passes gracefully WEST of Ruined Shrine
    (295.0, 340.0, 7.2),
    (365.0, 265.0, 7.8),   # Shallow natural creek ford near lower bend
    (480.0, 245.0, 8.5),   # South valley mossy meander
    (615.0, 255.0, 9.0),
    (745.0, 210.0, 9.5),
    (865.0, 148.0, 10.5),
    (968.0, 102.0, 11.5),  # SE drainage cleft toward Vriksha watershed
]


# ==============================================================================
# PROCEDURAL NOISE & LANDFORM PRIMITIVES (PURE NUMPY + SCIPY, FIXED SEED)
# ==============================================================================
def smootherstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0 + 1e-12), 0.0, 1.0)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def value_noise_2d(shape: tuple[int, int], grid_n: int, rng: np.random.Generator) -> np.ndarray:
    h, w = shape
    coarse = rng.random((grid_n + 3, grid_n + 3), dtype=np.float64)
    ys = np.linspace(1.0, grid_n + 1.0, h)
    xs = np.linspace(1.0, grid_n + 1.0, w)
    yy, xx = np.meshgrid(ys, xs, indexing="ij")
    return map_coordinates(coarse, [yy, xx], order=3, mode="nearest")


def fbm_2d(
    shape: tuple[int, int],
    rng: np.random.Generator,
    base_freq: int = 4,
    octaves: int = 6,
    lacunarity: float = 2.05,
    persistence: float = 0.48,
    ridged: bool = False,
) -> np.ndarray:
    acc = np.zeros(shape, dtype=np.float64)
    amp = 1.0
    norm = 0.0
    freq = float(base_freq)
    for _ in range(octaves):
        n = value_noise_2d(shape, max(2, int(round(freq))), rng)
        if ridged:
            n = 1.0 - np.abs(2.0 * n - 1.0)
            n = n * n
        acc += n * amp
        norm += amp
        amp *= persistence
        freq *= lacunarity
    acc /= norm
    return (acc - acc.min()) / (acc.max() - acc.min() + 1e-12)


def domain_warped_fbm(
    shape: tuple[int, int],
    rng: np.random.Generator,
    base_freq: int = 4,
    octaves: int = 6,
    warp_px: float = 48.0,
    ridged: bool = False,
) -> np.ndarray:
    h, w = shape
    wx = (fbm_2d(shape, rng, base_freq=3, octaves=3) - 0.5) * 2.0 * warp_px
    wy = (fbm_2d(shape, rng, base_freq=3, octaves=3) - 0.5) * 2.0 * warp_px
    raw = fbm_2d(shape, rng, base_freq=base_freq, octaves=octaves, ridged=ridged)
    yy, xx = np.meshgrid(np.arange(h, dtype=np.float64), np.arange(w, dtype=np.float64), indexing="ij")
    return map_coordinates(
        raw,
        [np.clip(yy + wy, 0, h - 1), np.clip(xx + wx, 0, w - 1)],
        order=1,
        mode="nearest",
    )


def gaussian_feature(
    X: np.ndarray, Y: np.ndarray,
    cx: float, cy: float, sx: float, sy: float,
    amp: float, angle_deg: float = 0.0,
) -> np.ndarray:
    th = math.radians(angle_deg)
    dx = X - cx
    dy = Y - cy
    xr = dx * math.cos(th) + dy * math.sin(th)
    yr = -dx * math.sin(th) + dy * math.cos(th)
    return amp * np.exp(-0.5 * ((xr / sx) ** 2 + (yr / sy) ** 2))


def sample_spline_distance(
    X: np.ndarray,
    Y: np.ndarray,
    waypoints: list[tuple[float, float, float]],
    n_samples: int = 700,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    pts = np.array(waypoints, dtype=np.float64)
    diffs = np.diff(pts[:, :2], axis=0)
    seg_lens = np.hypot(diffs[:, 0], diffs[:, 1])
    s_raw = np.concatenate([[0.0], np.cumsum(seg_lens)])
    s_norm = s_raw / s_raw[-1]

    cs_x = CubicSpline(s_norm, pts[:, 0], bc_type="natural")
    cs_y = CubicSpline(s_norm, pts[:, 1], bc_type="natural")
    cs_w = CubicSpline(s_norm, pts[:, 2], bc_type="natural")

    t_eval = np.linspace(0.0, 1.0, n_samples)
    sx = cs_x(t_eval)
    sy = cs_y(t_eval)
    sw = np.clip(cs_w(t_eval), 3.0, 25.0)

    h, w = X.shape
    min_d2 = np.full((h, w), np.inf, dtype=np.float64)
    best_idx = np.zeros((h, w), dtype=np.int32)

    chunk = 50
    for k0 in range(0, n_samples, chunk):
        k1 = min(n_samples, k0 + chunk)
        dx = X[:, :, None] - sx[None, None, k0:k1]
        dy = Y[:, :, None] - sy[None, None, k0:k1]
        d2 = dx * dx + dy * dy
        local_min_i = np.argmin(d2, axis=2)
        local_min_d2 = np.take_along_axis(d2, local_min_i[:, :, None], axis=2)[:, :, 0]
        better = local_min_d2 < min_d2
        min_d2 = np.where(better, local_min_d2, min_d2)
        best_idx = np.where(better, k0 + local_min_i, best_idx)

    return np.sqrt(min_d2), t_eval[best_idx], sw[best_idx], sx, sy


# ==============================================================================
# PHYSICALLY INSPIRED HYDRAULIC & THERMAL EROSION
# ==============================================================================
def simulate_hydraulic_erosion(
    H: np.ndarray,
    rng: np.random.Generator,
    n_droplets: int = 44000,
    max_steps: int = 60,
    inertia: float = 0.14,
    sediment_capacity_factor: float = 4.5,
    min_slope: float = 0.015,
    evaporate_speed: float = 0.024,
    deposit_speed: float = 0.24,
    erode_speed: float = 0.30,
    gravity: float = 4.0,
) -> tuple[np.ndarray, np.ndarray]:
    h_grid = H.copy()
    rows, cols = h_grid.shape
    flow_acc = np.zeros((rows, cols), dtype=np.float64)

    batch_size = 2000
    n_batches = n_droplets // batch_size

    brush_offsets = []
    brush_weights = []
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            w = max(0.0, 1.5 - math.hypot(dx, dy))
            brush_offsets.append((dy, dx))
            brush_weights.append(w)
    brush_weights = np.array(brush_weights, dtype=np.float64)
    brush_weights /= brush_weights.sum()

    for _ in range(n_batches):
        px = rng.uniform(3.0, cols - 4.0, size=batch_size)
        py = rng.uniform(3.0, rows - 4.0, size=batch_size)
        dx = np.zeros(batch_size, dtype=np.float64)
        dy = np.zeros(batch_size, dtype=np.float64)
        vel = np.ones(batch_size, dtype=np.float64)
        water = np.ones(batch_size, dtype=np.float64)
        sediment = np.zeros(batch_size, dtype=np.float64)
        alive = np.ones(batch_size, dtype=bool)

        for _step in range(max_steps):
            if not np.any(alive):
                break
            idx = np.where(alive)[0]
            x, y = px[idx], py[idx]
            ix = np.floor(x).astype(np.int32)
            iy = np.floor(y).astype(np.int32)
            fx, fy = x - ix, y - iy

            h00 = h_grid[iy, ix]
            h10 = h_grid[iy, ix + 1]
            h01 = h_grid[iy + 1, ix]
            h11 = h_grid[iy + 1, ix + 1]

            gx = (h10 - h00) * (1.0 - fy) + (h11 - h01) * fy
            gy = (h01 - h00) * (1.0 - fx) + (h11 - h10) * fx
            h_old = (h00 * (1.0 - fx) + h10 * fx) * (1.0 - fy) + (h01 * (1.0 - fx) + h11 * fx) * fy

            ndx = dx[idx] * inertia - gx * (1.0 - inertia)
            ndy = dy[idx] * inertia - gy * (1.0 - inertia)
            norm = np.hypot(ndx, ndy)
            zero_mask = norm < 1e-8
            if np.any(zero_mask):
                ang = rng.uniform(0.0, 2.0 * math.pi, size=int(zero_mask.sum()))
                ndx[zero_mask] = np.cos(ang)
                ndy[zero_mask] = np.sin(ang)
                norm[zero_mask] = 1.0
            ndx /= norm
            ndy /= norm

            nx, ny = x + ndx, y + ndy
            out_bounds = (nx < 2.0) | (nx >= cols - 3.0) | (ny < 2.0) | (ny >= rows - 3.0)
            alive[idx[out_bounds]] = False

            keep = ~out_bounds
            if not np.any(keep):
                break
            idx = idx[keep]
            ix, iy, fx, fy = ix[keep], iy[keep], fx[keep], fy[keep]
            h_old = h_old[keep]
            nx, ny, ndx, ndy = nx[keep], ny[keep], ndx[keep], ndy[keep]

            nix = np.floor(nx).astype(np.int32)
            niy = np.floor(ny).astype(np.int32)
            nfx, nfy = nx - nix, ny - niy
            nh00 = h_grid[niy, nix]
            nh10 = h_grid[niy, nix + 1]
            nh01 = h_grid[niy + 1, nix]
            nh11 = h_grid[niy + 1, nix + 1]
            h_new = (nh00 * (1.0 - nfx) + nh10 * nfx) * (1.0 - nfy) + (nh01 * (1.0 - nfx) + nh11 * nfx) * nfy

            dh = h_new - h_old
            cap = np.maximum(-dh, min_slope) * vel[idx] * water[idx] * sediment_capacity_factor
            np.add.at(flow_acc, (iy, ix), water[idx])

            dep_mask = (sediment[idx] > cap) | (dh > 0.0)
            er_mask = ~dep_mask

            if np.any(dep_mask):
                d_idx = idx[dep_mask]
                amount = np.where(
                    dh[dep_mask] > 0.0,
                    np.minimum(dh[dep_mask], sediment[d_idx]),
                    (sediment[d_idx] - cap[dep_mask]) * deposit_speed,
                )
                sediment[d_idx] -= amount
                dix, diy = ix[dep_mask], iy[dep_mask]
                dfx, dfy = fx[dep_mask], fy[dep_mask]
                np.add.at(h_grid, (diy, dix), amount * (1.0 - dfx) * (1.0 - dfy))
                np.add.at(h_grid, (diy, dix + 1), amount * dfx * (1.0 - dfy))
                np.add.at(h_grid, (diy + 1, dix), amount * (1.0 - dfx) * dfy)
                np.add.at(h_grid, (diy + 1, dix + 1), amount * dfx * dfy)

            if np.any(er_mask):
                e_idx = idx[er_mask]
                amount = np.minimum((cap[er_mask] - sediment[e_idx]) * erode_speed, -dh[er_mask] * 0.85)
                amount = np.clip(amount, 0.0, 0.45)
                sediment[e_idx] += amount
                eix, eiy = ix[er_mask], iy[er_mask]
                for (ody, odx), bw in zip(brush_offsets, brush_weights):
                    np.add.at(h_grid, (eiy + ody, eix + odx), -amount * bw)

            vel[idx] = np.sqrt(np.maximum(0.05, vel[idx] * vel[idx] - dh * gravity))
            water[idx] *= (1.0 - evaporate_speed)
            px[idx], py[idx] = nx, ny
            dx[idx], dy[idx] = ndx, ndy

    return h_grid, flow_acc


def simulate_thermal_weathering(
    H: np.ndarray,
    iterations: int = 30,
    talus_angle_deg: float = 36.5,
    rate: float = 0.24,
) -> tuple[np.ndarray, np.ndarray]:
    h = H.copy()
    talus_accum = np.zeros_like(h)
    tan_t = math.tan(math.radians(talus_angle_deg))

    neighbors = [
        (-1,  0, CELL_SIZE_M),
        ( 1,  0, CELL_SIZE_M),
        ( 0, -1, CELL_SIZE_M),
        ( 0,  1, CELL_SIZE_M),
        (-1, -1, CELL_SIZE_M * math.sqrt(2.0)),
        (-1,  1, CELL_SIZE_M * math.sqrt(2.0)),
        ( 1, -1, CELL_SIZE_M * math.sqrt(2.0)),
        ( 1,  1, CELL_SIZE_M * math.sqrt(2.0)),
    ]

    for _ in range(iterations):
        delta = np.zeros_like(h)
        for dy, dx, dist in neighbors:
            thresh = tan_t * dist
            shifted = np.roll(np.roll(h, -dy, axis=0), -dx, axis=1)
            diff = h - shifted
            excess = np.maximum(0.0, diff - thresh)
            transfer = excess * (rate / 8.0)
            if dy == -1:
                transfer[0, :] = 0.0
            elif dy == 1:
                transfer[-1, :] = 0.0
            if dx == -1:
                transfer[:, 0] = 0.0
            elif dx == 1:
                transfer[:, -1] = 0.0
            delta -= transfer
            recv = np.roll(np.roll(transfer, dy, axis=0), dx, axis=1)
            delta += recv
            talus_accum += recv
        h += delta

    return h, talus_accum


# ==============================================================================
# TERRAIN SYNTHESIS PIPELINE
# ==============================================================================
def compute_slope_deg(H: np.ndarray) -> np.ndarray:
    gy, gx = np.gradient(H, CELL_SIZE_M, CELL_SIZE_M)
    return np.rad2deg(np.arctan(np.hypot(gx, gy)))


def generate_prologue_terrain():
    rng = np.random.default_rng(SEED)
    print(f"[ANKURA Prologue] Generating {RES}x{RES} ({WORLD_SIZE_M:.0f}m x {WORLD_SIZE_M:.0f}m, {ELEV_RANGE_M:.0f}m Z) terrain (Seed={SEED})...")

    # Coordinate grid: row 0 = North (y=1000m), row RES-1 = South (y=0m)
    xs = np.linspace(0.0, WORLD_SIZE_M, RES)
    ys = np.linspace(WORLD_SIZE_M, 0.0, RES)
    X, Y = np.meshgrid(xs, ys)

    # 1. Domain-Warped Organic Mountain Amphitheater (NO boxy square walls!)
    macro_fbm = domain_warped_fbm((RES, RES), rng, base_freq=3, octaves=5, warp_px=65.0, ridged=False)
    ridge_fbm = domain_warped_fbm((RES, RES), rng, base_freq=4, octaves=6, warp_px=55.0, ridged=True)
    spur_fbm  = domain_warped_fbm((RES, RES), rng, base_freq=6, octaves=5, warp_px=38.0, ridged=True)
    detail_fbm = fbm_2d((RES, RES), rng, base_freq=20, octaves=4, persistence=0.52, ridged=False)

    # Warped coordinates for organic, meandering ridge boundaries
    warp_x = (fbm_2d((RES, RES), rng, base_freq=3, octaves=3) - 0.5) * 185.0
    warp_y = (fbm_2d((RES, RES), rng, base_freq=3, octaves=3) - 0.5) * 185.0
    Xw = X + warp_x
    Yw = Y + warp_y

    # Base undulating valley floor (rises gently SW -> NNE)
    H = 34.0 + 0.015 * X + 0.017 * Y + (macro_fbm - 0.48) * 28.0 + (detail_fbm - 0.5) * 4.5

    # Organic elliptical amphitheater bowl around valley center (490, 505), warped heavily
    rad_valley = np.hypot((Xw - 495.0) / 365.0, (Yw - 505.0) / 375.0)
    rim_weight = smootherstep(0.68, 1.38, rad_valley)

    # Open natural geological corridors in the rim:
    #  (a) SW Spawn Cove at (215, 235)
    #  (b) NNE Forgotten Village Valley Pass spanning P6 -> P7 (735, 815)
    #  (c) SE Stream Drainage Cleft at (925, 115)
    sw_cove_open  = 1.0 - 0.78 * np.exp(-0.5 * (((X - 225.0) / 135.0) ** 2 + ((Y - 240.0) / 135.0) ** 2))
    nne_pass_open = 1.0 - 0.88 * np.exp(-0.5 * (((X - 745.0) / 155.0) ** 2 + ((Y - 820.0) / 195.0) ** 2))
    se_cleft_open = 1.0 - 0.88 * np.exp(-0.5 * (((X - 920.0) / 135.0) ** 2 + ((Y - 110.0) / 110.0) ** 2))
    rim_weight = rim_weight * sw_cove_open * nne_pass_open * se_cleft_open

    H += rim_weight * (44.0 + 62.0 * ridge_fbm)

    # Asymmetrical interlocking Himalayan/Western-Ghats mountain massifs & valley spurs
    massifs = [
        # Western Guardian Escarpment peaks (dramatic jagged skyline to W/NW)
        (85,  620, 145, 220, 48.0,  16),
        (75,  330, 120, 175, 42.0, -12),
        (165, 885, 175, 140, 54.0,  22),
        # Northern Gatekeeper Peaks framing the Forgotten Village Pass
        (435, 915, 195, 125, 50.0,  -8),
        (615, 945, 115,  95, 38.0,  14),
        (965, 865, 105, 130, 46.0, -18),
        # Eastern Forested Ridge & Spurs protruding organically into the valley
        (915, 560, 145, 210, 46.0,  10),
        (855, 375, 130, 145, 34.0, -24),
        (745, 475,  95,  90, 18.0,  28),  # Internal wooded spur framing P5 meadow
        # Southern Charred Highland Bluffs behind Spawn
        (115, 105, 155, 125, 40.0,  25),
        (415,  80, 200, 110, 44.0,  -6),
        (695,  68, 165,  95, 36.0,  15),
        # Subtle internal hills creating cinematic framing & sightline reveals
        (445, 675, 115,  95, 22.0, -20),  # Central-North wooded knoll between NW hollow & P6
        (225, 325,  72,  68, 13.0,  15),  # Low rocky bluff P1 trail curves around
    ]
    for cx, cy, sx, sy, amp, ang in massifs:
        g = gaussian_feature(Xw, Yw, cx, cy, sx, sy, amp, ang)
        H += g * (0.58 + 0.62 * spur_fbm)

    # Subtle Deccan-basalt horizontal strata terraces on high mountain cliffs (> 75m)
    cliff_strata = np.sin(H * 0.38) * 1.1 * smootherstep(72.0, 115.0, H)
    H += cliff_strata

    # 2. Gentle Natural Valley Stream Depression (soft organic creek — NOT a deep canal!)
    stream_dist, stream_t, stream_w, st_sx, st_sy = sample_spline_distance(X, Y, STREAM_WAYPOINTS, n_samples=650)
    # Gently lower the valley floor along the meandering stream corridor before erosion
    # so hydraulic droplets naturally find and enrich the stream network!
    # Low SE drainage gradient toward SE cleft
    se_basin_drop = gaussian_feature(X, Y, 920, 110, 180, 150, 26.0, -20)
    H -= se_basin_drop
    # Soft shallow valley swale along the stream (only 6–9 m broad swale, 0 sharp cliff banks)
    swale_w = 1.0 - smootherstep(stream_w * 0.6, stream_w * 5.2, stream_dist)
    H -= swale_w * (7.5 + 4.5 * stream_t)

    # 3. Physically Inspired Hydraulic Erosion + Thermal Weathering
    print("  -> Running hydraulic erosion (44,000 droplets)...")
    H, flow_acc = simulate_hydraulic_erosion(H, rng, n_droplets=44000, max_steps=60)

    print("  -> Running thermal weathering (talus relaxation)...")
    H, talus_map = simulate_thermal_weathering(H, iterations=30, talus_angle_deg=36.5, rate=0.24)

    # Light high-frequency denoise while preserving sharp erosion gullies
    H = 0.80 * H + 0.20 * gaussian_filter(H, sigma=0.8)

    # 4. Sculpt & Grade Organic Winding Canonical Pilgrim Path (<= 10 deg longitudinal grade)
    print("  -> Sculpting organic canonical pilgrim trail & 7 story POI terraces...")
    path_dist, path_t, path_w, p_sx, p_sy = sample_spline_distance(X, Y, PATH_WAYPOINTS, n_samples=750)

    # Anchor path elevation smoothly to natural terrain + POI elevations
    poi_t_elev = []
    for _pid, _lbl, px, py, pelev, _fr, _br, _note in POIS:
        d2 = (p_sx - px) ** 2 + (p_sy - py) ** 2
        best_k = int(np.argmin(d2))
        poi_t_elev.append((best_k / (len(p_sx) - 1), pelev))
    # Add start & end anchors for spline extrapolation
    t_anchors = [0.0] + [pt[0] for pt in poi_t_elev] + [1.0]
    z_anchors = [47.5] + [pt[1] for pt in poi_t_elev] + [75.0]
    clean_t, clean_z = [t_anchors[0]], [z_anchors[0]]
    for tv, zv in zip(t_anchors[1:], z_anchors[1:]):
        if tv > clean_t[-1] + 1e-4:
            clean_t.append(tv)
            clean_z.append(zv)
    path_z_spline = CubicSpline(clean_t, clean_z, bc_type="clamped")
    path_target_z = np.clip(path_z_spline(path_t), 30.0, 78.0)

    # Wide gentle valley shoulder blends the path seamlessly into hillsides with zero road-cut cliffs
    path_grade_w = 1.0 - smootherstep(path_w * 0.9, path_w * 9.0, path_dist)
    H = H * (1.0 - path_grade_w) + path_target_z * path_grade_w

    # 5. Precision Flat Grading for all 7 Canonical POI Reservations
    poi_clear_mask = np.zeros((RES, RES), dtype=np.float64)
    for _pid, _lbl, px, py, pelev, flat_r, blend_r, _note in POIS:
        dist_p = np.hypot(X - px, Y - py)
        w_pad = 1.0 - smootherstep(flat_r, blend_r, dist_p)
        H = H * (1.0 - w_pad) + pelev * w_pad
        poi_clear_mask = np.maximum(poi_clear_mask, 1.0 - smootherstep(flat_r * 0.85, flat_r * 1.45, dist_p))

    # Subtle natural creek-bed cut ONLY away from path & POIs (shallow 2.2m soft creek bed)
    stream_protect = np.clip(1.0 - np.maximum(path_grade_w, poi_clear_mask), 0.0, 1.0)
    stream_bed_cut = (1.0 - smootherstep(stream_w * 0.45, stream_w * 2.0, stream_dist)) * stream_protect
    H -= stream_bed_cut * 2.2

    # Natural organic micro-relief across non-core terrain (adds rich 16-bit surface texture)
    micro = (fbm_2d((RES, RES), rng, base_freq=48, octaves=3, persistence=0.5) - 0.5) * 0.65
    H += micro * (1.0 - poi_clear_mask * 0.92)

    # 6. Normalize Exact Elevation Dynamic Range to [0.0, 150.0] meters
    h_min, h_max = float(H.min()), float(H.max())
    H_meters = (H - h_min) / (h_max - h_min + 1e-12) * ELEV_RANGE_M

    # Compute exact post-normalization POI metrics
    slope_deg = compute_slope_deg(H_meters)
    poi_stats = []
    for pid, lbl, px, py, _orig_e, flat_r, _br, note in POIS:
        col = int(round(px / CELL_SIZE_M))
        row = int(round((WORLD_SIZE_M - py) / CELL_SIZE_M))
        dist_p = np.hypot(X - px, Y - py)
        inner = dist_p <= (flat_r * 0.72)
        poi_stats.append({
            "id": pid,
            "name": lbl,
            "x_m": px,
            "y_m": py,
            "pixel_col": col,
            "pixel_row": row,
            "elev_m": float(H_meters[row, col]),
            "flat_radius_m": flat_r,
            "mean_slope_deg": float(slope_deg[inner].mean()),
            "max_slope_deg": float(slope_deg[inner].max()),
            "notes": note,
        })

    # ==========================================================================
    # LAYER WEIGHT MASKS (1009 x 1009 Unreal-Compatible Grayscale Masks)
    # ==========================================================================
    print("  -> Generating Unreal-compatible layer weight masks...")
    lap = H_meters - gaussian_filter(H_meters, sigma=4.0)
    flow_norm = np.log1p(flow_acc)
    flow_norm = np.clip(flow_norm / (np.percentile(flow_norm, 99.5) + 1e-12), 0.0, 1.0)
    talus_norm = np.clip(talus_map / (np.percentile(talus_map, 99.0) + 1e-12), 0.0, 1.0)

    mask_noise = fbm_2d((RES, RES), rng, base_freq=22, octaves=4, persistence=0.55)
    fine_noise = fbm_2d((RES, RES), rng, base_freq=55, octaves=3, persistence=0.5)

    # 1) SlopeMask (steepness weight 12 deg -> 38 deg)
    slope_mask = smootherstep(12.0, 38.0, slope_deg)

    # 2) PathMask (packed ochre earth / worn ancient pilgrim trail + shrine/clearing aprons)
    path_jitter = (mask_noise - 0.5) * 2.2
    path_core = 1.0 - smootherstep(path_w * 0.52 + path_jitter, path_w * 1.32 + path_jitter, path_dist)
    apron_mask = np.zeros((RES, RES), dtype=np.float64)
    for pid, _lbl, px, py, _e, flat_r, _br, _n in POIS:
        if pid in ("P2", "P3", "P4", "P6"):
            r_apron = flat_r * 0.72
            apron_mask = np.maximum(
                apron_mask,
                (1.0 - smootherstep(r_apron * 0.42, r_apron * 1.05, np.hypot(X - px, Y - py))) * 0.85,
            )
    path_mask = np.clip(np.maximum(path_core, apron_mask) * (0.85 + 0.15 * fine_noise), 0.0, 1.0)
    path_mask = gaussian_filter(path_mask, sigma=0.7)

    # Stream bed mask (shallow mossy creek pebbles)
    stream_mask = (1.0 - smootherstep(stream_w * 0.45, stream_w * 1.25, stream_dist)) * (1.0 - 0.65 * path_mask)

    # 3) RockMask (exposed basalt/granite cliffs, convex crags, high ridges, talus & stream pebbles)
    rock_from_slope = smootherstep(20.0, 35.0, slope_deg + (mask_noise - 0.5) * 6.0)
    rock_from_elev = smootherstep(96.0, 132.0, H_meters + (mask_noise - 0.5) * 14.0) * 0.85
    rock_from_conv = smootherstep(0.55, 2.5, lap) * smootherstep(11.0, 24.0, slope_deg) * 0.65
    rock_from_talus = talus_norm * smootherstep(14.0, 29.0, slope_deg) * 0.45
    rock_from_stream = stream_mask * 0.50
    rock_mask = np.clip(
        np.maximum.reduce([rock_from_slope, rock_from_elev, rock_from_conv, rock_from_talus, rock_from_stream]),
        0.0, 1.0,
    ) * (1.0 - 0.85 * path_mask)

    # 4) GrassMask (walkable valley meadows, mossy shrine clearings, gentle hillsides)
    grass_slope_ok = 1.0 - smootherstep(16.0, 29.0, slope_deg + (mask_noise - 0.5) * 5.0)
    grass_elev_ok = 1.0 - smootherstep(82.0, 118.0, H_meters + (mask_noise - 0.5) * 14.0)
    grass_mask = (
        grass_slope_ok
        * grass_elev_ok
        * (1.0 - 0.88 * path_mask)
        * (1.0 - 0.85 * rock_mask)
        * (1.0 - 0.75 * stream_mask)
    )
    grass_mask = np.clip(grass_mask * (0.78 + 0.28 * fine_noise), 0.0, 1.0)

    # 5) ForestMask (withered-to-living Indian forest canopy on valley flanks & ridges, cleared off path/POIs/stream)
    forest_slope_ok = 1.0 - smootherstep(19.0, 30.0, slope_deg + (mask_noise - 0.5) * 5.0)
    forest_elev_ok = smootherstep(12.0, 26.0, H_meters) * (1.0 - smootherstep(80.0, 112.0, H_meters + (mask_noise - 0.5) * 16.0))
    forest_clusters = smootherstep(0.32, 0.68, mask_noise + 0.22 * flow_norm)
    path_buffer = 1.0 - smootherstep(path_w * 1.15, path_w * 2.8, path_dist)
    stream_buffer = 1.0 - smootherstep(stream_w * 0.8, stream_w * 1.9, stream_dist)
    forest_mask = (
        forest_slope_ok
        * forest_elev_ok
        * forest_clusters
        * (1.0 - path_buffer)
        * (1.0 - stream_buffer)
        * (1.0 - poi_clear_mask)
        * (1.0 - 0.85 * rock_mask)
    )
    forest_mask = np.clip(forest_mask * 1.25, 0.0, 1.0)

    # ==========================================================================
    # EXPORT GENUINE 16-BIT HEIGHTMAP & 8-BIT UNREAL WEIGHT MASKS
    # ==========================================================================
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    h_u16 = np.round(np.clip(H_meters / ELEV_RANGE_M, 0.0, 1.0) * 65535.0).astype(np.uint16)
    hm_path = OUT_DIR / "ANKURA_Prologue_Heightmap_16bit.png"
    Image.fromarray(h_u16).save(hm_path, format="PNG")

    def save_u8_mask(arr: np.ndarray, filename: str) -> Path:
        u8 = np.round(np.clip(arr, 0.0, 1.0) * 255.0).astype(np.uint8)
        p = OUT_DIR / filename
        Image.fromarray(u8, mode="L").save(p, format="PNG")
        return p

    save_u8_mask(slope_mask,  "ANKURA_Prologue_SlopeMask.png")
    save_u8_mask(forest_mask, "ANKURA_Prologue_ForestMask.png")
    save_u8_mask(rock_mask,   "ANKURA_Prologue_RockMask.png")
    save_u8_mask(grass_mask,  "ANKURA_Prologue_GrassMask.png")
    save_u8_mask(path_mask,   "ANKURA_Prologue_PathMask.png")

    # ==========================================================================
    # RENDER PLANNING MAP & MULTI-PANEL TERRAIN PREVIEW
    # ==========================================================================
    print("  -> Rendering Prologue labelled top-down planning map...")
    render_planning_map(
        X, Y, H_meters, slope_deg, forest_mask, rock_mask, grass_mask, path_mask, stream_mask,
        p_sx, p_sy, st_sx, st_sy, poi_stats,
        OUT_DIR / "ANKURA_Prologue_PlanningMap.png",
    )

    print("  -> Rendering Prologue 3D & diagnostic terrain preview sheet...")
    render_terrain_preview(
        X, Y, H_meters, slope_deg, forest_mask, rock_mask, grass_mask, path_mask, stream_mask,
        p_sx, p_sy, poi_stats,
        OUT_DIR / "ANKURA_Prologue_TerrainPreview.png",
    )

    # ==========================================================================
    # QUANTITATIVE VALIDATION SUMMARY
    # ==========================================================================
    path_cols = np.clip(np.round(p_sx / CELL_SIZE_M).astype(int), 0, RES - 1)
    path_rows = np.clip(np.round((WORLD_SIZE_M - p_sy) / CELL_SIZE_M).astype(int), 0, RES - 1)
    path_elevs = H_meters[path_rows, path_cols]
    path_step_dist = np.hypot(np.diff(p_sx), np.diff(p_sy))
    path_grade_deg = np.rad2deg(np.arctan(np.abs(np.diff(path_elevs)) / (path_step_dist + 1e-9)))
    path_cross_slope = slope_deg[path_rows, path_cols]

    metrics = {
        "seed": SEED,
        "resolution": [RES, RES],
        "world_size_m": [WORLD_SIZE_M, WORLD_SIZE_M],
        "cell_size_m": round(CELL_SIZE_M, 6),
        "elevation_range_m": [round(float(H_meters.min()), 3), round(float(H_meters.max()), 3)],
        "u16_min": int(h_u16.min()),
        "u16_max": int(h_u16.max()),
        "unique_16bit_levels": int(np.unique(h_u16).size),
        "walkable_area_under_25deg_pct": round(float((slope_deg < 25.0).mean() * 100.0), 2),
        "path_length_m": round(float(path_step_dist.sum()), 1),
        "path_max_longitudinal_grade_deg": round(float(path_grade_deg.max()), 2),
        "path_mean_longitudinal_grade_deg": round(float(path_grade_deg.mean()), 2),
        "path_max_surface_slope_deg": round(float(path_cross_slope.max()), 2),
        "mask_coverage_pct": {
            "SlopeMask_gt50pct": round(float((slope_mask > 0.5).mean() * 100.0), 2),
            "ForestMask_gt35pct": round(float((forest_mask > 0.35).mean() * 100.0), 2),
            "RockMask_gt35pct": round(float((rock_mask > 0.35).mean() * 100.0), 2),
            "GrassMask_gt35pct": round(float((grass_mask > 0.35).mean() * 100.0), 2),
            "PathMask_gt35pct": round(float((path_mask > 0.35).mean() * 100.0), 2),
        },
        "pois": poi_stats,
    }

    print("\n=== PROLOGUE TERRAIN VALIDATION SUMMARY ===")
    print(json.dumps(metrics, indent=2))
    return metrics


def compute_hillshade(H: np.ndarray, azimuth_deg: float = 310.0, altitude_deg: float = 34.0) -> np.ndarray:
    gy, gx = np.gradient(H, CELL_SIZE_M, CELL_SIZE_M)
    slope = np.pi / 2.0 - np.arctan(np.hypot(gx, -gy) * 1.45)
    aspect = np.arctan2(-gx, -gy)
    az = math.radians(azimuth_deg)
    alt = math.radians(altitude_deg)
    hs = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip(hs, 0.0, 1.0)


def compose_biome_rgb(H, forest_mask, rock_mask, grass_mask, path_mask, stream_mask):
    hs = compute_hillshade(H, azimuth_deg=312.0, altitude_deg=33.0)
    hs_fill = compute_hillshade(H, azimuth_deg=135.0, altitude_deg=55.0)
    light = 0.40 + 0.70 * hs + 0.14 * hs_fill

    c_soil   = np.array([0.36, 0.30, 0.23])
    c_grass  = np.array([0.34, 0.45, 0.24])
    c_forest = np.array([0.16, 0.28, 0.15])
    c_rock   = np.array([0.34, 0.32, 0.31])
    c_ridge  = np.array([0.55, 0.50, 0.45])
    c_path   = np.array([0.66, 0.53, 0.37])
    c_water  = np.array([0.15, 0.48, 0.60])

    elev_hi = smootherstep(92.0, 145.0, H)[..., None]
    rock_col = c_rock * (1.0 - elev_hi) + c_ridge * elev_hi

    rgb = np.broadcast_to(c_soil, H.shape + (3,)).copy()
    rgb = rgb * (1.0 - grass_mask[..., None]) + c_grass * grass_mask[..., None]
    rgb = rgb * (1.0 - forest_mask[..., None] * 0.78) + c_forest * (forest_mask[..., None] * 0.78)
    rgb = rgb * (1.0 - rock_mask[..., None] * 0.90) + rock_col * (rock_mask[..., None] * 0.90)
    rgb = rgb * (1.0 - path_mask[..., None] * 0.88) + c_path * (path_mask[..., None] * 0.88)
    rgb = rgb * (1.0 - stream_mask[..., None] * 0.82) + c_water * (stream_mask[..., None] * 0.82)

    return np.clip(rgb * light[..., None], 0.0, 1.0)


def render_planning_map(
    X, Y, H, slope_deg, forest_mask, rock_mask, grass_mask, path_mask, stream_mask,
    p_sx, p_sy, st_sx, st_sy, poi_stats, out_path: Path,
):
    rgb = compose_biome_rgb(H, forest_mask, rock_mask, grass_mask, path_mask, stream_mask)

    fig = plt.figure(figsize=(18.5, 13.0), dpi=150, facecolor="#0e1118")
    ax = fig.add_axes([0.05, 0.06, 0.66, 0.84], facecolor="#0e1118")
    ax.imshow(rgb, origin="upper", extent=[0, WORLD_SIZE_M, 0, WORLD_SIZE_M], aspect="equal", zorder=1)

    cs = ax.contour(
        X, Y, H,
        levels=np.arange(10, 150, 10),
        colors="#f5ead6",
        linewidths=0.55,
        alpha=0.28,
        zorder=2,
    )
    ax.clabel(cs, levels=np.arange(20, 150, 20), inline=True, fontsize=7.0, fmt="%dm", colors="#fff4dc")

    for g in range(100, 1000, 100):
        ax.axvline(g, color="#ffffff", lw=0.45, alpha=0.14, zorder=2)
        ax.axhline(g, color="#ffffff", lw=0.45, alpha=0.14, zorder=2)

    ax.plot(st_sx, st_sy, color="#4dd2ff", lw=2.3, alpha=0.88, zorder=5)
    ax.plot(st_sx, st_sy, color="#0088bb", lw=5.2, alpha=0.24, zorder=4)

    ax.plot(p_sx, p_sy, color="#ffaa00", lw=6.5, alpha=0.30, solid_capstyle="round", zorder=6)
    ax.plot(p_sx, p_sy, color="#ffe285", lw=2.6, ls="-", alpha=0.96, solid_capstyle="round", zorder=7)

    # Cinematic sightline arrows
    sightlines = [
        ((205, 225), (355, 385)),
        ((545, 468), (775, 855)),
    ]
    for (x0, y0), (x1, y1) in sightlines:
        ax.annotate(
            "", xy=(x1, y1), xytext=(x0, y0),
            arrowprops=dict(arrowstyle="->", color="#63e6be", lw=1.2, ls="--", alpha=0.55),
            zorder=8,
        )

    callout_offsets = {
        "P1": (0, -82),
        "P2": (-155, 78),
        "P3": (135, -75),
        "P4": (160, -140),
        "P5": (155, 58),
        "P6": (-175, 55),
        "P7": (-185, -18),
    }
    poi_colors = {
        "P1": "#74c0fc",
        "P2": "#ffd43b",
        "P3": "#ffa94d",
        "P4": "#ffec99",
        "P5": "#ffe066",
        "P6": "#63e6be",
        "P7": "#ff8787",
    }

    for idx, ps in enumerate(poi_stats, start=1):
        px, py = ps["x_m"], ps["y_m"]
        col = poi_colors[ps["id"]]
        ax.add_patch(Circle((px, py), radius=ps["flat_radius_m"], facecolor=col, edgecolor=col,
                            alpha=0.18, lw=1.4, ls="--", zorder=9))
        ax.scatter([px], [py], s=140, color=col, edgecolor="#11131a", linewidth=1.3, zorder=12)
        ax.text(px, py, str(idx), color="#101218", fontsize=8.0, fontweight="bold", ha="center", va="center", zorder=13)

        ox, oy = callout_offsets[ps["id"]]
        tx, ty = px + ox, py + oy
        ax.annotate(
            f"{idx}. {ps['name']}\n({px:.0f}m, {py:.0f}m | Z={ps['elev_m']:.1f}m | {ps['mean_slope_deg']:.1f}°)",
            xy=(px, py), xytext=(tx, ty),
            ha="center", va="center", fontsize=7.6, fontweight="bold", color="#f8f3e6",
            bbox=dict(boxstyle="round,pad=0.30", facecolor="#121620", edgecolor=col, alpha=0.92, lw=1.3),
            arrowprops=dict(arrowstyle="-", color=col, lw=1.1, alpha=0.85),
            zorder=15,
        )

    landforms = [
        (72, 560,  "WESTERN GUARDIAN\nESCARPMENT\n(105–150m)", 84),
        (515, 68,  "SOUTHERN CHARRED RIM (90–130m)", 0),
        (922, 550, "EASTERN FORESTED\nRIDGE (90–135m)", -86),
        (375, 922, "NORTHWEST GATEKEEPER\nCRAGS (110–145m)", 0),
        (890, 195, "SE Stream Cleft\n(→ Vriksha Watershed)", 0),
        (235, 660, "NW Spring\nHollow", 0),
        (735, 345, "SE Woodland\nValley", 0),
    ]
    for lx, ly, ltxt, lrot in landforms:
        ax.text(
            lx, ly, ltxt, color="#efe5cf", fontsize=7.5, fontweight="bold", style="italic",
            ha="center", va="center", rotation=lrot, alpha=0.86, zorder=10,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="#0d1017", edgecolor="none", alpha=0.45),
        )

    crx, cry, crr = 935, 935, 36
    ax.add_patch(Circle((crx, cry), radius=crr, facecolor="#10141d", edgecolor="#d4af37", lw=1.4, alpha=0.9, zorder=16))
    ax.annotate("", xy=(crx, cry + crr - 6), xytext=(crx, cry - crr + 6),
                arrowprops=dict(arrowstyle="-|>", color="#ffe066", lw=1.8), zorder=17)
    ax.text(crx, cry + crr + 8, "N", color="#ffe066", fontsize=9.5, fontweight="bold", ha="center", va="bottom", zorder=18)

    ax.plot([40, 240], [32, 32], color="#ffe066", lw=3.0, zorder=17)
    ax.plot([40, 40], [24, 40], color="#ffe066", lw=2.0, zorder=17)
    ax.plot([140, 140], [26, 38], color="#ffe066", lw=1.4, zorder=17)
    ax.plot([240, 240], [24, 40], color="#ffe066", lw=2.0, zorder=17)
    ax.text(140, 44, "200 m  (Tile: 1,000 m × 1,000 m)", color="#ffe066", fontsize=7.8, fontweight="bold",
            ha="center", va="bottom", zorder=17,
            bbox=dict(boxstyle="round,pad=0.16", facecolor="#0e1118", edgecolor="#d4af37", alpha=0.85, lw=0.7))

    ax.set_xlim(0, WORLD_SIZE_M)
    ax.set_ylim(0, WORLD_SIZE_M)
    ax.set_xlabel("West → East (meters)", color="#d8ceb8", fontsize=9.5)
    ax.set_ylabel("South → North (meters)", color="#d8ceb8", fontsize=9.5)
    ax.tick_params(colors="#b8ae99", labelsize=8.5)
    for sp in ax.spines.values():
        sp.set_edgecolor("#d4af37")
        sp.set_linewidth(1.4)

    fig.text(0.05, 0.948, "ANKURA PROLOGUE: THE DEATH OF CREATION — LEVEL & TERRAIN PLANNING MAP",
             color="#ffe066", fontsize=16.5, fontweight="bold", ha="left", va="center")
    fig.text(0.05, 0.919,
             f"1,000 m × 1,000 m Isolated Prototype • 1009 × 1009 16-bit Heightmap • 150 m Elevation Range • Deterministic Seed {SEED}",
             color="#d8ceb8", fontsize=9.5, ha="left", va="center")

    side = fig.add_axes([0.73, 0.06, 0.25, 0.84], facecolor="#131722")
    side.set_xlim(0, 1)
    side.set_ylim(0, 1)
    side.axis("off")
    side.add_patch(FancyBboxPatch((0.01, 0.01), 0.98, 0.98, boxstyle="round,pad=0.015",
                                  facecolor="#131722", edgecolor="#d4af37", lw=1.4))

    side.text(0.5, 0.968, "CANONICAL PROLOGUE SEQUENCE", color="#ffe066", fontsize=10.5, fontweight="bold", ha="center", va="top")
    side.plot([0.06, 0.94], [0.938, 0.938], color="#d4af37", lw=0.9, alpha=0.7)

    y_cur = 0.905
    for idx, ps in enumerate(poi_stats, start=1):
        col = poi_colors[ps["id"]]
        side.scatter([0.09], [y_cur], s=110, color=col, edgecolor="#101218", lw=1.0)
        side.text(0.09, y_cur, str(idx), color="#101218", fontsize=7.5, fontweight="bold", ha="center", va="center")
        side.text(0.15, y_cur + 0.011, ps["name"], color="#f5eedc", fontsize=8.6, fontweight="bold", va="center", ha="left")
        side.text(0.15, y_cur - 0.014,
                  f"XY ({ps['x_m']:.0f}m, {ps['y_m']:.0f}m) • Z={ps['elev_m']:.1f}m • Pad r={ps['flat_radius_m']:.0f}m ({ps['mean_slope_deg']:.1f}°)",
                  color="#c2b8a3", fontsize=7.1, va="center", ha="left")
        side.text(0.15, y_cur - 0.036, ps["notes"], color="#9aa4b2", fontsize=6.7, va="center", ha="left")
        y_cur -= 0.082

    side.plot([0.06, 0.94], [0.335, 0.335], color="#d4af37", lw=0.9, alpha=0.7)
    side.text(0.5, 0.312, "BIOME & SYMBOL LEGEND", color="#ffe066", fontsize=9.8, fontweight="bold", ha="center", va="top")

    leg = [
        ("line", "#ffe285", "-",  "Traversable Pilgrim Trail (≤10° grade)"),
        ("line", "#4dd2ff", "-",  "Natural Meandering Valley Stream"),
        ("line", "#63e6be", "--", "Cinematic Sightline / Vista"),
        ("patch", "#2b4728", "",  "Forest Canopy Mask (Woodland Slopes)"),
        ("patch", "#57703d", "",  "Grass / Moss Meadow Mask (Walkable)"),
        ("patch", "#5c5754", "",  "Rock / Basalt Cliff & Talus Mask"),
    ]
    y_cur = 0.275
    for kind, c, ls, lbl in leg:
        if kind == "line":
            side.plot([0.06, 0.16], [y_cur, y_cur], color=c, lw=2.4, ls=ls)
        else:
            side.add_patch(FancyBboxPatch((0.06, y_cur - 0.009), 0.10, 0.018, boxstyle="square,pad=0", facecolor=c, edgecolor="#d8ceb8", lw=0.6))
        side.text(0.20, y_cur, lbl, color="#e8e0cf", fontsize=7.8, va="center", ha="left")
        y_cur -= 0.034

    side.plot([0.06, 0.94], [0.088, 0.088], color="#d4af37", lw=0.9, alpha=0.7)
    side.text(
        0.5, 0.046,
        "UE 5.9 LANDSCAPE SPEC\n"
        "1009×1009 • 16×16 Comp (63×63 Quads)\n"
        "Scale XY: 99.2063 (1000m) | Scale Z: 29.2969 (150m)",
        color="#d4c7ab", fontsize=7.3, ha="center", va="center", linespacing=1.35,
    )

    fig.savefig(out_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def render_terrain_preview(
    X, Y, H, slope_deg, forest_mask, rock_mask, grass_mask, path_mask, stream_mask,
    p_sx, p_sy, poi_stats, out_path: Path,
):
    rgb = compose_biome_rgb(H, forest_mask, rock_mask, grass_mask, path_mask, stream_mask)

    fig = plt.figure(figsize=(20, 12.5), dpi=140, facecolor="#0d1017")
    fig.text(0.03, 0.962, "ANKURA PROLOGUE TERRAIN — 3D PERSPECTIVE, BIOME, DIAGNOSTIC & PATH PROFILE PREVIEW",
             color="#ffe066", fontsize=16, fontweight="bold", ha="left", va="center")
    fig.text(0.03, 0.935,
             f"1009×1009 16-bit Heightfield • 1,000 m × 1,000 m × 150 m • Hydraulic + Thermal Erosion • Seed {SEED}",
             color="#d8ceb8", fontsize=9.5, ha="left", va="center")

    # Panel 1: 3D Oblique Sunlit Terrain Render looking SW -> NNE up the Prologue Valley
    ax3d = fig.add_axes([0.02, 0.41, 0.50, 0.50], projection="3d", facecolor="#0d1017")
    step = 4
    Xs = X[::step, ::step]
    Ys = Y[::step, ::step]
    Hs = H[::step, ::step]
    Cs = rgb[::step, ::step, :]
    ax3d.plot_surface(
        Xs, Ys, Hs,
        facecolors=Cs,
        rstride=1, cstride=1,
        linewidth=0, antialiased=True, shade=False,
    )
    p_cols = np.clip(np.round(p_sx / CELL_SIZE_M).astype(int), 0, RES - 1)
    p_rows = np.clip(np.round((WORLD_SIZE_M - p_sy) / CELL_SIZE_M).astype(int), 0, RES - 1)
    p_z = H[p_rows, p_cols] + 2.5
    ax3d.plot(p_sx, p_sy, p_z, color="#ffe066", lw=2.2, zorder=20)
    for i, ps in enumerate(poi_stats, 1):
        ax3d.scatter([ps["x_m"]], [ps["y_m"]], [ps["elev_m"] + 4.5], color="#ff6b6b", edgecolor="#ffe066", s=38, depthshade=False)
        ax3d.text(ps["x_m"], ps["y_m"], ps["elev_m"] + 12.0, f"P{i}", color="#fff3cc", fontsize=7.5, fontweight="bold")

    ax3d.view_init(elev=30, azim=-132)
    ax3d.set_box_aspect((1.0, 1.0, 0.24))
    ax3d.set_xlim(0, 1000)
    ax3d.set_ylim(0, 1000)
    ax3d.set_zlim(0, 155)
    ax3d.set_title("A. 3D Oblique Terrain Render (View SW → NNE up Prologue Valley)", color="#ffe066", fontsize=10.5, fontweight="bold", pad=4)
    ax3d.set_xlabel("East (m)", color="#c8bfa8", fontsize=8)
    ax3d.set_ylabel("North (m)", color="#c8bfa8", fontsize=8)
    ax3d.set_zlabel("Elev (m)", color="#c8bfa8", fontsize=8)
    ax3d.tick_params(colors="#a8a090", labelsize=7)
    ax3d.xaxis.pane.fill = False
    ax3d.yaxis.pane.fill = False
    ax3d.zaxis.pane.fill = False
    ax3d.grid(False)

    # Panel 2: Shaded Top-Down Hypsometric Elevation
    ax_el = fig.add_axes([0.55, 0.47, 0.41, 0.43], facecolor="#0d1017")
    hypso = LinearSegmentedColormap.from_list(
        "hypso",
        ["#143642", "#265947", "#5a7a42", "#9e8b4e", "#8c5c3e", "#634c48", "#c7bfb5"],
    )
    im = ax_el.imshow(H, origin="upper", extent=[0, 1000, 0, 1000], cmap=hypso, vmin=0, vmax=150)
    hs = compute_hillshade(H)
    ax_el.imshow(hs, origin="upper", extent=[0, 1000, 0, 1000], cmap="gray", alpha=0.36)
    ax_el.plot(p_sx, p_sy, color="#ffe066", lw=1.8)
    for i, ps in enumerate(poi_stats, 1):
        ax_el.scatter([ps["x_m"]], [ps["y_m"]], s=48, color="#ffe066", edgecolor="#111111", lw=0.8, zorder=10)
        dy_lbl = 18 if i != 4 else -24
        ax_el.text(ps["x_m"] + 16, ps["y_m"] + dy_lbl, f"P{i}", color="#ffffff", fontsize=7.5, fontweight="bold", zorder=11)
    cbar = fig.colorbar(im, ax=ax_el, fraction=0.044, pad=0.02)
    cbar.set_label("Elevation (m)", color="#d8ceb8", fontsize=8.5)
    cbar.ax.tick_params(colors="#c8bfa8", labelsize=7.5)
    ax_el.set_title("B. Hypsometric Elevation & Shaded Relief (0–150 m)", color="#ffe066", fontsize=10.5, fontweight="bold")
    ax_el.set_xlabel("East (m)", color="#c8bfa8", fontsize=8)
    ax_el.set_ylabel("North (m)", color="#c8bfa8", fontsize=8)
    ax_el.tick_params(colors="#a8a090", labelsize=7.5)

    # Panel 3: Slope & Walkability Diagnostic
    ax_sl = fig.add_axes([0.04, 0.06, 0.28, 0.31], facecolor="#0d1017")
    slope_cmap = LinearSegmentedColormap.from_list(
        "walk_slope",
        [(0.0, "#1b4332"), (0.28, "#52b788"), (0.50, "#f4d35e"), (0.72, "#ee6c4d"), (1.0, "#8d0801")],
    )
    ims = ax_sl.imshow(np.clip(slope_deg, 0, 50), origin="upper", extent=[0, 1000, 0, 1000], cmap=slope_cmap, vmin=0, vmax=50)
    ax_sl.plot(p_sx, p_sy, color="#ffffff", lw=1.5, ls="--")
    cb2 = fig.colorbar(ims, ax=ax_sl, fraction=0.048, pad=0.02)
    cb2.set_label("Slope (°)", color="#d8ceb8", fontsize=8)
    cb2.ax.tick_params(colors="#c8bfa8", labelsize=7)
    ax_sl.set_title("C. Slope Walkability (<25° Green/Yellow, >35° Cliff)", color="#ffe066", fontsize=9.5, fontweight="bold")
    ax_sl.tick_params(colors="#a8a090", labelsize=7)

    # Panel 4: Mask Composite
    ax_mk = fig.add_axes([0.36, 0.06, 0.25, 0.31], facecolor="#0d1017")
    comp = np.zeros((RES, RES, 3), dtype=np.float64)
    comp[..., 0] = np.clip(rock_mask * 0.85 + path_mask * 0.95, 0, 1)
    comp[..., 1] = np.clip(forest_mask * 0.85 + grass_mask * 0.38 + path_mask * 0.78 + stream_mask * 0.65, 0, 1)
    comp[..., 2] = np.clip(stream_mask * 0.95 + rock_mask * 0.30, 0, 1)
    ax_mk.imshow(comp, origin="upper", extent=[0, 1000, 0, 1000])
    ax_mk.set_title("D. Layer Masks (Red=Rock, Green=Forest/Grass, Gold=Path)", color="#ffe066", fontsize=9.2, fontweight="bold")
    ax_mk.tick_params(colors="#a8a090", labelsize=7)

    # Panel 5: Longitudinal Elevation Profile along Canonical Pilgrim Path (auto-scaled cleanly!)
    ax_pr = fig.add_axes([0.65, 0.08, 0.32, 0.29], facecolor="#141824")
    dists = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(p_sx), np.diff(p_sy)))])
    elevs = H[p_rows, p_cols]
    y_lo = max(0.0, float(elevs.min()) - 8.0)
    y_hi = float(elevs.max()) + 12.0
    ax_pr.fill_between(dists, y_lo, elevs, color="#d4a359", alpha=0.28)
    ax_pr.plot(dists, elevs, color="#ffe066", lw=2.3)

    prof_offsets = {
        1: (20.0,  3.8),
        2: (-36.0, 4.2),
        3: (-5.0, -5.2),
        4: (44.0,  4.2),
        5: (0.0,   3.8),
        6: (-18.0, 4.0),
        7: (-22.0, 4.0),
    }
    for i, ps in enumerate(poi_stats, 1):
        d2 = (p_sx - ps["x_m"]) ** 2 + (p_sy - ps["y_m"]) ** 2
        k = int(np.argmin(d2))
        ax_pr.scatter([dists[k]], [elevs[k]], color="#ff6b6b", edgecolor="#ffe066", s=48, zorder=10)
        dx_o, dy_o = prof_offsets[i]
        ax_pr.text(dists[k] + dx_o, elevs[k] + dy_o, f"P{i} ({elevs[k]:.0f}m)", color="#f8f3e6", fontsize=7.0, fontweight="bold", ha="center")

    ax_pr.set_ylim(y_lo, y_hi)
    ax_pr.set_xlim(0, dists[-1])
    ax_pr.grid(True, color="#ffffff", alpha=0.12, lw=0.6)
    ax_pr.set_title("E. Canonical Pilgrim Trail Elevation Profile (P1 → P7)", color="#ffe066", fontsize=9.5, fontweight="bold")
    ax_pr.set_xlabel("Distance Along Trail (m)", color="#c8bfa8", fontsize=8)
    ax_pr.set_ylabel("Elevation (m)", color="#c8bfa8", fontsize=8)
    ax_pr.tick_params(colors="#a8a090", labelsize=7.5)
    for sp in ax_pr.spines.values():
        sp.set_edgecolor("#d4af37")

    fig.savefig(out_path, dpi=140, facecolor=fig.get_facecolor())
    plt.close(fig)


if __name__ == "__main__":
    generate_prologue_terrain()
