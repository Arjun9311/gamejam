#!/usr/bin/env python3
"""
ANKURA — The Last Seed of Eternity (AFTERFIST)
Phase C: Master World Top-Down Cartographic Terrain Planning Map Generator

Generates a high-resolution, reproducibly seeded (SEED=202601) labelled top-down
planning map covering the entire canonical world:
  - Prologue (SW) -> Ch.01 -> Ch.02 -> Ch.03 -> Ch.04 -> Ch.05 -> Ch.06 -> Ch.07 -> Ch.08 (NW)
  - Vriksha of Eternity / Epilogue Basin (South-Center)

Includes:
  - Synthesized continental elevation relief & contour lines
  - Mountain ranges, valleys, volcanic caldera, flooded basin, floating sky/time/void tiers
  - Rivers, waterfalls, natural drainage network & molten lava channels
  - Biomes (Forest, Village, Volcanic, Flooded, Sky Sanctuary, Storm Highland, Temporal Echo, Void)
  - Ancient temples & shrines, traversable main/sub paths, combat encounter zones,
    boss arenas, cinematic viewpoints, chapter transition routes, scale bar & legend.

Output:
  Documentation/Terrain/ANKURA_Master_World_PlanningMap.png
"""

from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, Polygon, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap

SEED = 202601
WORLD_W_M = 8000.0
WORLD_H_M = 5000.0
GRID_W = 800
GRID_H = 500


def fbm_2d(h: int, w: int, seed: int, octaves: int = 5, persistence: float = 0.5) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float64)
    amp = 1.0
    total_amp = 0.0
    for i in range(octaves):
        sigma = max(1.0, (min(h, w) / 6.0) / (2 ** i))
        noise = rng.standard_normal((h, w))
        acc += gaussian_filter(noise, sigma=sigma) * amp
        total_amp += amp
        amp *= persistence
    acc /= total_amp
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-12)
    return acc


def gaussian_bump(X, Y, cx, cy, sx, sy, amp, angle_deg=0.0):
    th = np.deg2rad(angle_deg)
    dx = X - cx
    dy = Y - cy
    xr = dx * np.cos(th) + dy * np.sin(th)
    yr = -dx * np.sin(th) + dy * np.cos(th)
    return amp * np.exp(-0.5 * ((xr / sx) ** 2 + (yr / sy) ** 2))


def synthesize_world_relief():
    xs = np.linspace(0.0, WORLD_W_M, GRID_W)
    ys = np.linspace(0.0, WORLD_H_M, GRID_H)
    X, Y = np.meshgrid(xs, ys)

    base = fbm_2d(GRID_H, GRID_W, SEED, octaves=5, persistence=0.52)
    detail = fbm_2d(GRID_H, GRID_W, SEED + 77, octaves=4, persistence=0.55)

    # Continental elevation scaffold (meters, conceptual 0..900m terrestrial + elevated sky/cosmic tiers)
    H = 140.0 + 140.0 * base + 45.0 * detail

    # Western Guardian Mountain Wall (West border behind Prologue, Ch.01, Ch.02)
    H += gaussian_bump(X, Y, 350, 2100, 420, 1500, 340.0, -8)
    H += gaussian_bump(X, Y, 650, 400, 500, 320, 210.0, 15)  # SW rim behind Prologue

    # Prologue valley depression inside SW highlands
    H -= gaussian_bump(X, Y, 920, 780, 340, 260, 115.0, 20)

    # Ch.01 Forgotten Village foothills terrace
    H += gaussian_bump(X, Y, 1550, 1650, 480, 360, 75.0, 10)
    H -= gaussian_bump(X, Y, 1550, 1650, 260, 200, 55.0, 10)

    # Ch.02 Forest of the Dead Roots lush basin flanked by NW cliffs
    H += gaussian_bump(X, Y, 1750, 3200, 620, 380, 240.0, -15)
    H -= gaussian_bump(X, Y, 2550, 2320, 520, 400, 115.0, 5)

    # Ash Ravine separating Ch.02 and Ch.03
    H -= gaussian_bump(X, Y, 3420, 2550, 170, 520, 130.0, -18)

    # Ch.03 Temple of Eternal Flames — Central Volcanic Massif
    H += gaussian_bump(X, Y, 4250, 2950, 680, 560, 420.0, -10)
    H += gaussian_bump(X, Y, 4300, 3150, 260, 220, 180.0, 0)
    H -= gaussian_bump(X, Y, 4300, 2900, 140, 110, 75.0, 0)  # Caldera terrace

    # Ch.04 The Drowned Kingdom — Sunken East-Southeast Basin
    H -= gaussian_bump(X, Y, 5580, 1720, 760, 520, 240.0, 8)
    H += gaussian_bump(X, Y, 6420, 1680, 310, 360, 220.0, -10)  # Eastern Headland Deity Cliff

    # South-Center Vriksha of Eternity Valley + Flanking Jagged Spires
    H -= gaussian_bump(X, Y, 3900, 820, 780, 420, 135.0, 0)
    H += gaussian_bump(X, Y, 2850, 520, 380, 260, 230.0, 12)
    H += gaussian_bump(X, Y, 4880, 520, 420, 280, 220.0, -12)
    H += gaussian_bump(X, Y, 3900, 880, 160, 140, 85.0, 0)  # Sacred Vriksha Mound

    # Elevated Celestial & Cosmic Upper Tiers (Ch.05, Ch.06, Ch.07, Ch.08)
    H += gaussian_bump(X, Y, 6880, 2920, 600, 440, 360.0, 12)  # Ch.05 Sky Plateau
    H += gaussian_bump(X, Y, 5480, 3920, 660, 460, 410.0, -15)  # Ch.06 Thunder Highlands
    H += gaussian_bump(X, Y, 3820, 4200, 620, 420, 380.0, 0)    # Ch.07 Prison of Time
    H += gaussian_bump(X, Y, 2120, 4080, 680, 480, 340.0, 10)   # Ch.08 End of Eternity

    # Subtle coastal / abyss drop at southern & eastern rims
    south_drop = np.clip((420.0 - Y) / 420.0, 0.0, 1.0)
    H -= 110.0 * (south_drop ** 2)

    H = np.clip(H, 0.0, 920.0)
    return X, Y, H


def compute_hillshade(H, azimuth=315.0, altitude=42.0):
    gy, gx = np.gradient(H, WORLD_H_M / GRID_H, WORLD_W_M / GRID_W)
    slope = np.pi / 2.0 - np.arctan(np.hypot(gx, gy) * 1.8)
    aspect = np.arctan2(-gx, gy)
    az = np.deg2rad(azimuth)
    alt = np.deg2rad(altitude)
    shaded = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip(shaded, 0.0, 1.0)


def draw_polyline(ax, pts, color, lw=2.5, ls="-", alpha=0.95, zorder=10, glow_color=None, glow_lw=6.0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    if glow_color:
        ax.plot(xs, ys, color=glow_color, lw=glow_lw, ls=ls, alpha=0.32, solid_capstyle="round", zorder=zorder - 1)
    ax.plot(xs, ys, color=color, lw=lw, ls=ls, alpha=alpha, solid_capstyle="round", zorder=zorder)


def build_master_map():
    X, Y, H = synthesize_world_relief()
    hs = compute_hillshade(H)

    # Custom mythic topographic palette (deep sunken water -> emerald valleys -> ochre foothills -> basalt highlands -> celestial peaks)
    topo_cmap = LinearSegmentedColormap.from_list(
        "ankura_topo",
        [
            (0.00, "#0c2b3b"),  # Drowned depths
            (0.14, "#15495c"),  # Submerged terrace
            (0.24, "#244734"),  # Low forest valley
            (0.36, "#3b5a36"),  # Moss & fertile basin
            (0.48, "#6a5c41"),  # Foothills & ruined village ground
            (0.62, "#5c4a3e"),  # Rocky mountain ridges
            (0.76, "#463c47"),  # High volcanic / storm crags
            (0.90, "#6d6073"),  # Celestial cloud peaks
            (1.00, "#b8a898"),  # Highest alpine / sky crests
        ],
    )

    norm_H = H / 920.0
    rgb = topo_cmap(norm_H)[..., :3]

    # Blend subtle biome tint overlays matching the canonical World Map regions
    def tint_region(rgb_arr, cx, cy, sx, sy, color_hex, strength):
        w = np.exp(-0.5 * (((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2))[..., None] * strength
        c = np.array(matplotlib.colors.to_rgb(color_hex))[None, None, :]
        return rgb_arr * (1.0 - w) + c * w

    rgb = tint_region(rgb, 920, 780, 480, 380, "#5c4a35", 0.35)   # Prologue charred highlands
    rgb = tint_region(rgb, 1550, 1650, 520, 400, "#805a33", 0.32) # Ch.01 Forgotten Village warm ochre
    rgb = tint_region(rgb, 2550, 2320, 640, 480, "#1f6e3d", 0.45) # Ch.02 Forest of Dead Roots emerald
    rgb = tint_region(rgb, 4250, 2950, 640, 520, "#a83316", 0.48) # Ch.03 Temple of Eternal Flames volcanic
    rgb = tint_region(rgb, 5580, 1720, 760, 520, "#0e7c94", 0.62) # Ch.04 Drowned Kingdom turquoise
    rgb = tint_region(rgb, 6880, 2920, 620, 440, "#d4b46a", 0.44) # Ch.05 Kingdom Above Clouds golden sky
    rgb = tint_region(rgb, 5480, 3920, 660, 460, "#4b2d73", 0.50) # Ch.06 Thunder War storm violet
    rgb = tint_region(rgb, 3820, 4200, 620, 420, "#b58b38", 0.42) # Ch.07 Prison of Time golden clockwork
    rgb = tint_region(rgb, 2120, 4080, 740, 500, "#381459", 0.65) # Ch.08 End of Eternity cosmic void
    rgb = tint_region(rgb, 3900, 850, 620, 380, "#c79a36", 0.46)  # Vriksha of Eternity golden basin

    # Apply directional hillshading
    shade_factor = 0.55 + 0.65 * hs[..., None]
    rgb = np.clip(rgb * shade_factor, 0.0, 1.0)

    fig = plt.figure(figsize=(22, 13.5), dpi=150, facecolor="#0d1017")
    ax = fig.add_axes([0.035, 0.055, 0.74, 0.855], facecolor="#0d1017")
    ax.imshow(rgb, origin="lower", extent=[0, WORLD_W_M, 0, WORLD_H_M], aspect="equal", zorder=1)

    # Topographic elevation contours
    cs = ax.contour(
        X, Y, H,
        levels=np.arange(80, 880, 75),
        colors="#f0e4cc",
        linewidths=0.45,
        alpha=0.22,
        zorder=2,
    )
    ax.clabel(cs, levels=np.arange(155, 850, 150), inline=True, fontsize=6.5, fmt="%dm", colors="#efe2c6")

    # Subtle 1 km reference grid
    for gx in range(1000, int(WORLD_W_M), 1000):
        ax.axvline(gx, color="#ffffff", lw=0.4, alpha=0.10, zorder=2)
    for gy in range(1000, int(WORLD_H_M), 1000):
        ax.axhline(gy, color="#ffffff", lw=0.4, alpha=0.10, zorder=2)

    # Prologue 1 km x 1 km isolated playable tile boundary box
    prologue_rect = mpatches.Rectangle(
        (420, 280), 1000, 1000,
        linewidth=2.0, edgecolor="#ffd46b", facecolor="none", linestyle="--", zorder=14
    )
    ax.add_patch(prologue_rect)
    ax.text(
        420, 1320, "PROLOGUE TILE (1 km × 1 km)",
        color="#ffe28a", fontsize=7.6, fontweight="bold", ha="left", zorder=15,
        bbox=dict(boxstyle="round,pad=0.22", facecolor="#141821", edgecolor="#ffd46b", alpha=0.88, lw=0.9),
    )

    # --- RIVERS, DRAINAGE & MOLTEN CHANNELS ---
    rivers = [
        # Western cliff waterfall -> Ch.01/Ch.02 gorge -> Vriksha Basin -> South sea
        [(1350, 3200), (1680, 2850), (1950, 2320), (2180, 1780), (2550, 1320), (3120, 1050), (3620, 820), (3820, 350), (3850, 60)],
        # Prologue valley stream joining southern drainage
        [(640, 960), (880, 780), (1180, 680), (1620, 760), (2150, 1020), (2550, 1320)],
        # Forest northern tributary -> Ash Ravine -> Vriksha Basin
        [(2350, 3320), (2650, 2950), (2980, 2450), (3320, 1980), (3550, 1450), (3760, 1020), (3860, 760)],
        # Ch.03 subterranean water channel -> Ch.04 Drowned Kingdom -> Southern falls
        [(4550, 2650), (4920, 2240), (5280, 1940), (5580, 1720), (5580, 1220), (5520, 640), (5460, 120)],
        # Ch.05 Sky waterfalls plunging off floating islands toward Ch.04
        [(6420, 2720), (6260, 2320), (6020, 1980), (5780, 1820)],
        [(7180, 2680), (7120, 2250), (6950, 1880)],
    ]
    for r in rivers:
        draw_polyline(ax, r, color="#4dd2ff", lw=2.3, alpha=0.88, zorder=5, glow_color="#0099cc", glow_lw=5.8)

    # Molten lava rivers around Ch.03 Temple of Eternal Flames
    lava_rivers = [
        [(4120, 3280), (4320, 3040), (4640, 2840), (4920, 2620), (5080, 2420)],
        [(3950, 3120), (4020, 2820), (3840, 2540), (3660, 2340)],
    ]
    for lr in lava_rivers:
        draw_polyline(ax, lr, color="#ff6a1a", lw=2.5, alpha=0.92, zorder=6, glow_color="#ff2200", glow_lw=6.5)

    # --- CANONICAL MAIN STORY PATH & CHAPTER TRANSITION ROUTES ---
    # Exact canonical progression from World Map & Illustrated Story
    main_route = [
        (920, 780),    # Prologue
        (1140, 1080),
        (1320, 1380),
        (1550, 1650),  # Ch.01
        (1980, 1820),  # Root passage under village shrine
        (2320, 2060),
        (2550, 2380),  # Ch.02
        (3120, 2560),  # Living Root Bridge across Ash Ravine
        (3720, 2740),
        (4280, 2900),  # Ch.03
        (4720, 2480),  # Sealed Water Channel
        (5180, 2020),
        (5580, 1740),  # Ch.04
        (6020, 2120),  # Pillar of Wind ascent
        (6580, 2680),
        (6920, 2980),  # Ch.05
        (6520, 3360),  # Aligned Floating Sky Islands
        (5960, 3660),
        (5420, 3920),  # Ch.06
        (4820, 4040),  # Gateway into Realm of Time
        (4280, 4160),
        (3800, 4220),  # Ch.07
        (3200, 4180),  # Doorway to the Starless Void
        (2640, 4080),
        (2120, 4080),  # Ch.08
    ]
    draw_polyline(ax, main_route, color="#ffe285", lw=3.0, alpha=0.96, zorder=8, glow_color="#ffaa00", glow_lw=8.0)

    # Sub-paths / exploration routes (canonical dashed trails)
    sub_paths = [
        [(920, 780), (1550, 760), (2350, 820), (3180, 900), (3900, 860)],  # Southern Pilgrim Path -> Vriksha
        [(1550, 1650), (1180, 2120), (880, 2550)],                          # Western Guardian Cliff Overlook
        [(2550, 2380), (2250, 2850), (1920, 3160)],                         # Northern Root Falls Shrine trail
        [(5580, 1740), (6180, 1700), (6360, 1700)],                         # Eastern Carved Deity Headland
        [(3800, 4220), (3840, 3780), (4160, 3950)],                         # Temporal Echo Islands loop
    ]
    for sp in sub_paths:
        draw_polyline(ax, sp, color="#e8d6b0", lw=1.4, ls=(0, (4, 3)), alpha=0.78, zorder=7)

    # --- TRANSITION ROUTE ANNOTATIONS ---
    transitions = [
        (2060, 1660, "T1: Root Passage\n(Beneath Shrine)"),
        (3400, 2380, "T2: Living Root Bridge\n(Over Ash Ravine)"),
        (4980, 2280, "T3: Sealed Water Channel"),
        (6150, 2290, "T4: Pillar of Wind\n(Sky Ascent)"),
        (6120, 3520, "T5: Aligned Sky Islands"),
        (4720, 4260, "T6: Time Realm Gateway"),
        (3000, 4340, "T7: Starless Void Doorway"),
    ]
    for tx, ty, tlabel in transitions:
        ax.text(
            tx, ty, tlabel, color="#fff3cc", fontsize=7.0, ha="center", va="center", zorder=16,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#1c1f2b", edgecolor="#c9a45c", alpha=0.86, lw=0.75),
        )

    # --- COMBAT ENCOUNTER ZONES (Crimson crossed markers / dashed rings) ---
    combat_zones = [
        (1400, 1520, "Wandering Husks"),
        (2250, 2080, "Stone Circle Beasts"),
        (2780, 2120, "Thorn-Covered Husks"),
        (3860, 2760, "Armoured Shield Husks"),
        (5240, 1860, "Spectral Soldiers"),
        (6660, 2800, "Winged Sentinels"),
        (5720, 3760, "Endless War Spirits"),
        (3840, 3840, "Temporal Echo Encounters"),
    ]
    for cx, cy, clabel in combat_zones:
        ring = Circle((cx, cy), radius=125, facecolor="#c92a2a", edgecolor="#ff8787", alpha=0.26, lw=1.2, ls="--", zorder=9)
        ax.add_patch(ring)
        ax.scatter([cx], [cy], marker="X", s=46, color="#ff6b6b", edgecolor="#2b0a0a", linewidth=0.8, zorder=11)

    # --- ANCIENT TEMPLES & SHRINES (Gold diamonds) ---
    shrines = [
        (920, 780, "Ruined Shrine"),
        (1740, 1780, "Village Shrine"),
        (2550, 2520, "Root Heart Circle"),
        (4300, 2920, "Flame Mountain Temple"),
        (5600, 1740, "Submerged Archive"),
        (7020, 3060, "Highest Sky Sanctuary"),
        (5380, 3960, "Storm Citadel"),
        (3800, 4280, "Clockwork Sanctum"),
    ]
    for sx, sy, _ in shrines:
        ax.scatter([sx], [sy], marker="D", s=65, color="#ffd43b", edgecolor="#1e1508", linewidth=1.0, zorder=12)

    # --- BOSS ARENA LOCATIONS (Red-gold skull/star ring markers) ---
    bosses = [
        (1780, 1820, "Boss: Hollow Chief"),
        (2560, 2600, "Boss: Vanaasura"),
        (4320, 2980, "Boss: Agnivakra"),
        (5640, 1720, "Boss: Abyssal Serpent"),
        (7060, 3100, "Boss: Vayuraksha"),
        (5380, 4000, "Boss: Vajrakaal"),
        (3800, 4340, "Boss: Kaalantaka"),
        (2100, 4120, "Final Boss: Shunya (3-Phase)"),
    ]
    for bx, by, blabel in bosses:
        ax.scatter([bx], [by], marker="*", s=185, color="#ff4d4d", edgecolor="#ffe066", linewidth=1.1, zorder=13)

    # --- CINEMATIC VIEWPOINTS (Cyan eye/triangle markers) ---
    viewpoints = [
        (610, 960, "VP1: Prologue Overlook"),
        (860, 2560, "VP2: Guardian Cliff Relief"),
        (3900, 1180, "VP3: Vriksha Valley Vista"),
        (6340, 1680, "VP4: Carved Deity Headland"),
        (6860, 2620, "VP5: Cloud-Fall Horizon"),
        (2520, 3760, "VP6: Starless Void Rim"),
    ]
    for vx, vy, vlabel in viewpoints:
        ax.scatter([vx], [vy], marker="^", s=72, color="#63e6be", edgecolor="#08241d", linewidth=0.9, zorder=13)
        ax.text(
            vx, vy - 115, vlabel, color="#96f2d7", fontsize=6.8, ha="center", va="top", fontweight="bold", zorder=15,
            bbox=dict(boxstyle="round,pad=0.16", facecolor="#0d171c", edgecolor="#38d9a9", alpha=0.82, lw=0.6),
        )

    # --- CHAPTER REGION CALLOUT BADGES ---
    chapters = [
        (920, 470,  "PROLOGUE", "The Death of Creation", "First Seed Awakening • Ruined Shrine", "#e9c46a"),
        (1250, 1980, "CHAPTER 01", "The Forgotten Village", "Boss: Hollow Chief • Unlock: Divine Spark", "#f4a261"),
        (2550, 2900, "CHAPTER 02", "Forest of the Dead Roots", "Boss: Vanaasura • Unlock: Earth & Regen", "#52b788"),
        (4300, 3420, "CHAPTER 03", "Temple of Eternal Flames", "Boss: Agnivakra • Unlock: Agni Blade", "#f95738"),
        (5600, 1320, "CHAPTER 04", "The Drowned Kingdom", "Boss: Abyssal Serpent • Unlock: Water Shield", "#48cae4"),
        (7220, 3460, "CHAPTER 05", "Kingdom Above the Clouds", "Boss: Vayuraksha • Unlock: Wind Dash", "#ffd166"),
        (5540, 4400, "CHAPTER 06", "The Thunder War", "Boss: Vajrakaal • Unlock: Vajra Strike", "#b197fc"),
        (3820, 4660, "CHAPTER 07", "The Prison of Time", "Boss: Kaalantaka • Unlock: Kaal Shift", "#f5cb5c"),
        (1950, 4580, "CHAPTER 08", "The End of Eternity", "Final Boss: Shunya • Unlock: Creation Burst", "#cc5de8"),
        (3900, 520,  "VRIKSHA BASIN / EPILOGUE", "A New Beginning", "Mythic Creation Anchor & Rebirth Stream", "#ffe066"),
    ]
    for cx, cy, code, title, sub, accent in chapters:
        ax.text(
            cx, cy, f"{code}\n{title}\n{sub}",
            color="#f8f4e8", fontsize=7.6, ha="center", va="center", fontweight="bold", zorder=18,
            linespacing=1.22,
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#12151f", edgecolor=accent, alpha=0.92, lw=1.6),
        )

    # --- GEOGRAPHIC LANDMARK LABELS (Mountain Ranges, Basins, Ravines) ---
    geo_labels = [
        (320, 1950, "WESTERN GUARDIAN\nMOUNTAIN RANGE", 84),
        (1820, 3360, "NORTHWEST\nCASCADE CLIFFS", 0),
        (3410, 2860, "ASH RAVINE", 72),
        (4340, 2320, "MOLTEN CALDERA\nSLOPES", 0),
        (2850, 360, "SOUTHERN SPIRES", 0),
        (4900, 360, "BASALT PILLARS", 0),
    ]
    for gx, gy, glabel, rot in geo_labels:
        ax.text(
            gx, gy, glabel, color="#d8ceb8", fontsize=7.2, ha="center", va="center",
            rotation=rot, style="italic", fontweight="bold", alpha=0.82, zorder=14,
        )

    # --- COMPASS ROSE (Bottom-Right inside map) ---
    crx, cry, crr = 7550, 480, 260
    ax.add_patch(Circle((crx, cry), radius=crr, facecolor="#10141d", edgecolor="#d4af37", lw=1.6, alpha=0.9, zorder=18))
    ax.annotate("", xy=(crx, cry + crr - 35), xytext=(crx, cry - crr + 35),
                arrowprops=dict(arrowstyle="-|>", color="#ffe066", lw=2.0), zorder=19)
    ax.plot([crx - crr + 45, crx + crr - 45], [cry, cry], color="#d4af37", lw=1.2, zorder=19)
    ax.text(crx, cry + crr + 55, "N", color="#ffe066", fontsize=11, fontweight="bold", ha="center", va="bottom", zorder=20)
    ax.text(crx, cry - crr - 45, "S", color="#d4af37", fontsize=9, fontweight="bold", ha="center", va="top", zorder=20)
    ax.text(crx - crr - 45, cry, "W", color="#d4af37", fontsize=9, fontweight="bold", ha="right", va="center", zorder=20)
    ax.text(crx + crr + 45, cry, "E", color="#d4af37", fontsize=9, fontweight="bold", ha="left", va="center", zorder=20)

    # --- SCALE BAR (Bottom-Left inside map) ---
    sbx, sby = 300, 120
    ax.plot([sbx, sbx + 1000], [sby, sby], color="#ffe066", lw=3.0, zorder=19)
    ax.plot([sbx, sbx], [sby - 40, sby + 40], color="#ffe066", lw=2.0, zorder=19)
    ax.plot([sbx + 500, sbx + 500], [sby - 25, sby + 25], color="#ffe066", lw=1.4, zorder=19)
    ax.plot([sbx + 1000, sbx + 1000], [sby - 40, sby + 40], color="#ffe066", lw=2.0, zorder=19)
    ax.text(sbx + 500, sby + 65, "1,000 m (1 km)  •  Continental Span: 8 km × 5 km", color="#ffe066",
            fontsize=8.2, fontweight="bold", ha="center", va="bottom", zorder=19,
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#0d1017", edgecolor="#d4af37", alpha=0.85, lw=0.7))

    ax.set_xlim(0, WORLD_W_M)
    ax.set_ylim(0, WORLD_H_M)
    ax.set_xlabel("West → East (meters)", color="#d8ceb8", fontsize=9.5)
    ax.set_ylabel("South → North (meters)", color="#d8ceb8", fontsize=9.5)
    ax.tick_params(colors="#b8ae99", labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor("#d4af37")
        spine.set_linewidth(1.4)

    # --- TITLE HEADER ---
    fig.text(
        0.035, 0.945,
        "ANKURA: THE LAST SEED OF ETERNITY  —  MASTER WORLD TERRAIN PLANNING MAP",
        color="#ffe066", fontsize=17.5, fontweight="bold", ha="left", va="center",
    )
    fig.text(
        0.035, 0.918,
        "AFTERFIST Canonical Geography • Prologue + Chapters 01–08 + Epilogue • Hydrology, Elevation Contours, Combat Zones, Boss Arenas & Transitions (Seed 202601)",
        color="#d8ceb8", fontsize=9.8, ha="left", va="center",
    )

    # --- RIGHT-HAND SIDEBAR PANEL (Legend + Progression Summary) ---
    side = fig.add_axes([0.79, 0.055, 0.195, 0.855], facecolor="#131722")
    side.set_xlim(0, 1)
    side.set_ylim(0, 1)
    side.axis("off")
    side.add_patch(FancyBboxPatch((0.01, 0.01), 0.98, 0.98, boxstyle="round,pad=0.015",
                                  facecolor="#131722", edgecolor="#d4af37", lw=1.4))

    side.text(0.5, 0.965, "CARTOGRAPHIC LEGEND", color="#ffe066", fontsize=11, fontweight="bold", ha="center", va="top")
    side.plot([0.08, 0.92], [0.935, 0.935], color="#d4af37", lw=0.9, alpha=0.7)

    legend_items = [
        ("line", "#ffe285", "-",  "Main Story Path (Canonical)"),
        ("line", "#e8d6b0", "--", "Sub-Path / Exploration Route"),
        ("line", "#4dd2ff", "-",  "Rivers, Falls & Natural Drainage"),
        ("line", "#ff6a1a", "-",  "Molten Stone / Lava Channels"),
        ("box",  "#ffd46b", "--", "Prologue 1 km × 1 km Tile"),
        ("mark", "#ffd43b", "D",  "Ancient Temple / Shrine"),
        ("mark", "#ff4d4d", "*",  "Canonical Boss Arena"),
        ("mark", "#ff6b6b", "X",  "Combat Encounter Zone"),
        ("mark", "#63e6be", "^",  "Cinematic Viewpoint"),
    ]
    y_cur = 0.905
    for kind, col, style, text in legend_items:
        if kind == "line":
            side.plot([0.07, 0.19], [y_cur, y_cur], color=col, lw=2.6, ls=style)
        elif kind == "box":
            side.add_patch(mpatches.Rectangle((0.08, y_cur - 0.011), 0.10, 0.022, facecolor="none", edgecolor=col, lw=1.5, ls=style))
        else:
            side.scatter([0.13], [y_cur], marker=style, s=75 if style != "*" else 130, color=col, edgecolor="#111111", lw=0.8)
        side.text(0.23, y_cur, text, color="#ede5d4", fontsize=8.5, va="center", ha="left")
        y_cur -= 0.036

    side.plot([0.08, 0.92], [0.565, 0.565], color="#d4af37", lw=0.9, alpha=0.7)
    side.text(0.5, 0.545, "CANONICAL CHAPTER PROGRESSION", color="#ffe066", fontsize=10, fontweight="bold", ha="center", va="top")

    prog_lines = [
        ("Prologue", "Death of Creation • Ruined Shrine", "#e9c46a"),
        ("Ch. 01", "Forgotten Village → Hollow Chief", "#f4a261"),
        ("Ch. 02", "Dead Roots → Vanaasura (Earth)", "#52b788"),
        ("Ch. 03", "Eternal Flames → Agnivakra (Fire)", "#f95738"),
        ("Ch. 04", "Drowned Kingdom → Serpent (Water)", "#48cae4"),
        ("Ch. 05", "Above Clouds → Vayuraksha (Wind)", "#ffd166"),
        ("Ch. 06", "Thunder War → Vajrakaal (Lightning)", "#b197fc"),
        ("Ch. 07", "Prison of Time → Kaalantaka (Time)", "#f5cb5c"),
        ("Ch. 08", "End of Eternity → Shunya (Creation)", "#cc5de8"),
        ("Epilogue", "A New Beginning • Reborn Vriksha", "#ffe066"),
    ]
    y_cur = 0.505
    for tag, desc, col in prog_lines:
        side.text(0.06, y_cur, tag, color=col, fontsize=8.0, fontweight="bold", va="center", ha="left")
        side.text(0.28, y_cur, desc, color="#dcd4c4", fontsize=7.6, va="center", ha="left")
        y_cur -= 0.038

    side.plot([0.08, 0.92], [0.125, 0.125], color="#d4af37", lw=0.9, alpha=0.7)
    side.text(
        0.5, 0.068,
        "TERRAIN ARCHITECTURE\n"
        "• Terrestrial Spine: SW → Central → SE\n"
        "• Aerial / Cosmic Ascent: E → NE → N → NW\n"
        "• Elevation Range: 0 m – 920 m (macro)\n"
        "• Prologue Tile: 1,000 m × 1,000 m / 150 m Z",
        color="#c8bfa8", fontsize=7.6, ha="center", va="center", linespacing=1.35,
    )

    out_path = Path("Documentation/Terrain/ANKURA_Master_World_PlanningMap.png")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"Saved Master World Planning Map: {out_path.resolve()}")


if __name__ == "__main__":
    build_master_map()
