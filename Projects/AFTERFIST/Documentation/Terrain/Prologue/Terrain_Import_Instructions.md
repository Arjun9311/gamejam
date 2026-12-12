# ANKURA Prologue — Unreal Engine 5.9 Import & Gaea 3.0 Integration Guide

**Project:** AFTERFIST — *ANKURA: The Last Seed of Eternity*  
**Scope:** Prologue Prototype Terrain (*The Death of Creation*)  
**Status:** Generated & Validated — **DO NOT IMPORT until user approval & AURA AI Unreal lock clearance**  
**Deterministic Seed:** `20260401` (`generate_ankura_terrain.py`)

---

## 1. Generated Prologue Terrain Package (`Documentation/Terrain/Prologue/`)

| File | Resolution | Format / Bit Depth | Purpose |
| :--- | :---: | :---: | :--- |
| `ANKURA_Prologue_Heightmap_16bit.png` | `1009 × 1009` | 16-bit Grayscale PNG (`I;16`) | Primary Unreal Landscape & Gaea 3 heightfield (`62,098` unique elevation levels, exact `0.0 m – 150.0 m` span) |
| `ANKURA_Prologue_SlopeMask.png` | `1009 × 1009` | 8-bit Grayscale PNG (`L`) | Steepness weight mask (`12°–38°` smooth ramp) for cliff tri-planar blending & foliage exclusion |
| `ANKURA_Prologue_ForestMask.png` | `1009 × 1009` | 8-bit Grayscale PNG (`L`) | Woodland canopy / PCG tree scatter density mask (cleared off trail, stream, and all 7 story pads) |
| `ANKURA_Prologue_RockMask.png` | `1009 × 1009` | 8-bit Grayscale PNG (`L`) | Exposed basalt/granite cliff, ridge crest, talus, and wet stream-rock weight layer |
| `ANKURA_Prologue_GrassMask.png` | `1009 × 1009` | 8-bit Grayscale PNG (`L`) | Walkable misty highland grass, moss meadow, and undergrowth weight layer |
| `ANKURA_Prologue_PathMask.png` | `1009 × 1009` | 8-bit Grayscale PNG (`L`) | Packed ochre earth pilgrim trail & shrine/clearing aprons linking P1 → P7 |
| `ANKURA_Prologue_PlanningMap.png` | `2775 × 1950` | RGB PNG | Labelled top-down level-design map with contours, stream, sightlines & 7 POI specs |
| `ANKURA_Prologue_TerrainPreview.png` | `2800 × 1750` | RGB PNG | 5-panel visual preview (3D oblique render, hypsometric relief, walkability, mask composite, trail elevation profile) |
| `generate_ankura_terrain.py` | — | Python 3.12 | Reproducible generator (`numpy`, `scipy`, `pillow`, `matplotlib`) |
| `Terrain_Import_Instructions.md` | — | Markdown | This Unreal Engine 5.9 & Gaea 3.0 workflow guide |

---

## 2. Unreal Engine 5.9 Landscape Import Settings (When Approved)

> **Safety Rule:** Always create a **new, isolated level** (e.g., `/Game/Maps/Prologue/L_Prologue_TerrainPrototype`) for terrain testing. Never modify `Lvl_Combat`, combat Blueprints, combat HUD, `BP_PrologueDirector`, or canonical DataTables.

### 2.1 Landscape Geometry & Exact Scale Math

1. Open **Landscape Mode** (`Shift + 2`) → **Manage** → **New** → **Import from File**.
2. Set **Heightmap File** to `Documentation/Terrain/Prologue/ANKURA_Prologue_Heightmap_16bit.png`.
3. Confirm Unreal automatically detects `1009 × 1009` and configure the exact component grid:

| Parameter | Recommended Exact 1,000 m Value | Alternative 1 m/Vertex Value | Notes |
| :--- | :---: | :---: | :--- |
| **Heightmap Resolution** | `1009 × 1009` | `1009 × 1009` | Exact UE recommended size (`1008 + 1`) |
| **Section Size** | `63 × 63 Quads` | `63 × 63 Quads` | Optimal LOD balance for 1 km tile |
| **Sections Per Component** | `1 × 1 Section` *(or `2 × 2`)* | `1 × 1 Section` | `16 × 16` components (`1×1`) or `8 × 8` components (`2×2`) |
| **Number of Components** | `16 × 16` *(or `8 × 8` with `2×2`)* | `16 × 16` | Total quads = `1008 × 1008` |
| **Location X / Y** | `0.0` / `0.0` | `0.0` / `0.0` | Places NW corner `(row=0, col=0)` cleanly at origin |
| **Location Z** | **`7500.0`** cm *(+75 m)* | **`7500.0`** cm | Shifts vertical range from `[-75 m, +75 m]` to clean `[0 m, +150 m]` |
| **Scale X** | **`99.206349`** | `100.0` | `100,000 cm / 1008 = 99.206349` → exact `1,000.0 m` width (`100.0` gives `1,008.0 m`) |
| **Scale Y** | **`99.206349`** | `100.0` | Exact `1,000.0 m` length |
| **Scale Z** | **`29.296875`** | **`29.296875`** | UE formula: `DesiredRange_m / 512.0 × 100.0 = 150 / 512 × 100 = 29.296875` |

> **Height Formula Verification:**  
> In Unreal Engine, `WorldZ_cm = LandscapeLocationZ + (Uint16 - 32768) × (1 / 128) × ScaleZ`.  
> With `LandscapeLocationZ = 7500.0` and `ScaleZ = 29.296875`:
> - `Uint16 = 0` → `7500 + (-32768 / 128) × 29.296875 = 0.0 cm` (`0.0 m`)
> - `Uint16 = 65535` → `7500 + (32767 / 128) × 29.296875 = 14999.77 cm` (`150.0 m`)

### 2.2 Landscape Material & Layer Weightmap Assignment

Create a Landscape Material (`M_ANKURA_Prologue_Landscape`) with a `LandscapeLayerBlend` node containing these **5 Weight-Blended / Non-Weight-Blended Target Layers** (order from bottom to top):

1. **`Grass`** *(Weight-Blended)* ← Import `ANKURA_Prologue_GrassMask.png` (Indian misty highland grass / moss soil)
2. **`ForestFloor`** *(Weight-Blended)* ← Import `ANKURA_Prologue_ForestMask.png` (damp fallen leaves, dark woodland roots; also drive **Landscape Grass Type / PCG Forest Scatter**!)
3. **`Rock`** *(Weight-Blended)* ← Import `ANKURA_Prologue_RockMask.png` (tri-planar dark Deccan basalt / weathered granite cliff rock)
4. **`Path`** *(Weight-Blended)* ← Import `ANKURA_Prologue_PathMask.png` (packed warm ochre dirt, ancient mossy flagstones near Shrine & Checkpoint)
5. **`SlopeDetail`** *(Non-Weight-Blended / Data Layer)* ← Import `ANKURA_Prologue_SlopeMask.png` (optional mask to blend exposed cliff micro-normal, gravel streaks, and suppress foliage above `24°`)

> **Important:** Right-click each target layer in the Landscape Import panel → **Import from File** → select the corresponding `1009 × 1009` 8-bit PNG mask. Ensure every mask uses **Weight-Blended Layer (normal)** except `SlopeDetail` (Non-Weight-Blended).

### 2.3 Canonical Prologue POI Coordinates (Unreal World Space)

Assuming Landscape Actor `Location = (0, 0, 7500 cm)` and `Scale = (99.206349, 99.206349, 29.296875)` (where PNG top-left `row=0, col=0` is NW `(X=0, Y=0)` and `+X = East`, `+Y = South`):

| Seq | Canonical Location | Planning Map `(East m, North m)` | UE World `X` (cm) | UE World `Y` (cm) | UE World `Z` (cm) | Flat Pad Radius | Mean / Max Slope | Story Beat Reservation |
| :-: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | **Aaranya's Playable Spawn** | `(205, 225)` | `20,500` | `77,500` | `1,474` | `18 m` | `0.04° / 0.11°` | PlayerStart facing NNE toward Ruined Shrine silhouette |
| **2** | **Ruined Shrine** | `(365, 395)` | `36,500` | `60,500` | `1,359` | `22 m` | `0.17° / 1.74°` | Stepped weathered Indian stone shrine beside valley stream |
| **3** | **Injured Bird** | `(402, 412)` | `40,200` | `58,800` | `1,320` | `12 m` | `0.05° / 0.08°` | Directly beside Ruined Shrine; Aaranya binds wing with cloth strip |
| **4** | **Buried Seed** | `(415, 418)` | `41,500` | `58,200` | `1,321` | `10 m` | `0.04° / 0.10°` | Immediately beneath/adjacent to bird; drop of blood awakens seed |
| **5** | **Golden Seed Awakening** | `(545, 468)` | `54,500` | `53,200` | `1,203` | `26 m` | `0.06° / 0.13°` | Ceremonial amphitheater clearing; golden light & bird flight over valley |
| **6** | **Checkpoint** | `(645, 668)` | `64,500` | `33,200` | `2,249` | `18 m` | `0.05° / 0.12°` | Stone cairn / sanctuary overlook framing both Shrine & Village Pass |
| **7** | **Forgotten Village Exit** | `(788, 868)` | `78,800` | `13,200` | `3,333` | `24 m` | `0.06° / 0.13°` | NNE mountain-pass saddle & chapter transition gate to Ch. 01 |

*(If you leave Landscape Actor `Location Z = 0.0`, subtract `7500` cm from every UE World `Z` value above.)*

### 2.4 Recommended Free UE 5.9 Environment Assets (Zero Budget)
- **Quixel Megascans (Fab Free / UE Built-in):** Indian Sandstone / Deccan Basalt rock assemblies, mossy forest floor surfaces, ancient carved temple ruin trims, charred dead tree trunks, highland grass & fern clumps.
- **Lighting & Atmosphere:** UE 5.9 `SkyAtmosphere` + `VolumetricCloud` + `ExponentialHeightFog` (warm amber-gold low-angle dawn sun from the East-Northeast, cool misty blue-slate shadow fill, subtle valley ground fog in the stream hollow).
- **Water:** Place a spline-based water ribbon (Unreal **Water Plugin** `WaterBodyRiver` or free translucent flow shader) along the natural creek path from `(220, 735)` through `(278, 425)` out to `(968, 102)`.

---

## 3. Phase F — Gaea 3.0.0.3000 Integration Guide (Installed Version)

### 3.1 Phase B Automation & License Audit Summary

- **Installed Software:** QuadSpinner **Gaea 3** (`v3.0.0.3000`, `C:\Program Files\QuadSpinner\Gaea 3\Gaea.exe`).
- **License Edition:** **Community Edition** (free non-commercial edition; `edition.dat` unlicensed).
- **CLI Availability:** `Gaea.Swarm.exe` (`Gaea Build Swarm 3.0.0.3000`) is installed, **but license-locked to Professional Edition and higher**. Running `Gaea.Swarm.exe --Operation Preflight` empirically returns:
  > `Build Swarm only works with Professional Edition and higher. Use the Build command in the Build menu in Gaea.`
- **EULA Compliance:** Gaea 3 EULA Section 4.3 prohibits unauthorized UI automation, RPA, MCP bridges, or reverse-engineered `.terrain` file generation. Accordingly, no fabricated `.terrain` binary/JSON files were generated; instead, the Python heightfield pipeline delivers a 100% Gaea-ready 16-bit PNG, and the exact manual **Gaea 3.0.0.3000** node graph below lets you apply optional hero Gaea hydraulic/thermal enhancement inside the GUI.

> **Community Edition Resolution Fit:** Gaea Community Edition supports up to `1K` (`1024 × 1024`) builds—our `1009 × 1009` Unreal Landscape resolution fits **directly inside Community Edition's 1K export limit** with zero downscaling!

### 3.2 Exact Manual Gaea 3.0.0.3000 Node Graph (Hero Erosion Enhancement Pass)

All node names below are verified directly against Gaea 3.0.0.3000's shipped node catalog (`Help.json`).

#### Step 1 — Project & Build Settings
1. Launch **Gaea 3** → Create a new blank project (`ANKURA_Prologue_Gaea3.terrain`).
2. Open **Build Settings** (top toolbar / `F6`):
   - **Definition / Resolution:** `1009 × 1009` (select **Unreal Engine** preset or custom `1009`, `1K` range).
   - **Scale → Width:** `1000 m`
   - **Scale → Height:** `150 m`
   - **Output Folder:** `Documentation/Terrain/Prologue/Gaea3_Output`

#### Step 2 — Node Graph & Exact Port Connections

```text
[Import: Heightmap] ──► [HydroFix] ──► [Erosion2] ──► [Thermal] ──► [Debris] ──► (B) [Combine: Blend] ──► [Unreal]
        │                                  │              │                           ▲        │
        │                                  │ (Flow/Wear)  │ (Talus)                   │ (A)    ├──► [Slope] ──► [Export: SlopeMask]
        └──────────────────────────────────┴──────────────┴───────────────────────────┘        ├──► [RockMap] ──► [Export: RockMask]
                                                                                      ▲        └──► [Trees] ──► [Export: ForestMask]
[Import: PathMask] ──► [Adjust: Blur/Expand] ──► [Mask: Invert] ──(Mask Port)─────────┘
```

#### Step 3 — Exact Node Settings (Verified Gaea 3.0 Nodes)

1. **`Import` (Node 1 — Rename: `Import_Heightmap`)**
   - **File:** `Documentation/Terrain/Prologue/ANKURA_Prologue_Heightmap_16bit.png`
   - **Interpretation:** `Heightfield` (16-bit grayscale, linear, `Scale = 100%`, `Offset = 0%`).
2. **`Import` (Node 2 — Rename: `Import_PathProtection`)**
   - **File:** `Documentation/Terrain/Prologue/ANKURA_Prologue_PathMask.png`
   - Connect to **`Blur`** (`Radius = 4–6`, `Iterations = 2`) → **`Adjust`** (`Clip` / `Gain` to widen the protective road & shrine envelope) → **`Mask`** (check **Invert** if masking erosion directly, OR use directly as the blend mask on the final `Combine` node so `Input A = Original Import_Heightmap` stays 100% intact on the trail and all 7 story pads!).
3. **`HydroFix`** *(Connect `Import_Heightmap.Out` → `HydroFix.In`)*
   - Ensures continuous drainage slopes across ridges before erosion without altering macro elevations.
   - **Strength:** `15%–25%` (subtle pass only so POI elevations remain anchored).
4. **`Erosion2`** *(Connect `HydroFix.Out` → `Erosion2.In`)*
   - **Duration:** `0.8 – 1.2` (moderate secondary hero detail — Python already applied macro erosion)
   - **Downcutting:** `0.25 – 0.35`
   - **Erosion Scale:** `180 m – 260 m` (crisp medium-scale Indian monsoon gullies on mountain faces)
   - **Bed Load / Deposition:** `0.30` (soft alluvial fans at cliff bases)
   - **Outputs Used:** `Out` (Height), `Flow` (drainage streaks), `Wear` (exposed rock scour), `Deposits` (sediment).
5. **`Thermal`** *(Connect `Erosion2.Out` → `Thermal.In`)*
   - **Talus Angle:** `36° – 38°` (matches realistic basalt/granite scree)
   - **Strength:** `0.22 – 0.30`
   - **Output Used:** `Out` (Height), `Deposits` (talus scree mask).
6. **`Debris`** *(Optional micro-boulder pass: Connect `Thermal.Out` → `Debris.In`)*
   - **Strength:** `10% – 15%` (adds fine weathered rock scree along steep flanks).
7. **`Combine` (Protect Playable Path & Story Pads)**
   - **Input A:** `Import_Heightmap.Out` (original graded flat story pads & trail)
   - **Input B:** `Debris.Out` (or `Thermal.Out`)
   - **Mask Port:** Inverted blurred `PathProtection` mask (white on mountains/slopes, black on trail & shrine terraces)
   - **Mode:** `Blend` (`Ratio = 100%`) → Guarantees **100% of Gaea 3's micro-erosion detail appears on cliffs, peaks, and forest hills while preserving exact `< 1°` flatness on all 7 canonical POIs and `< 10°` trail grade!**
8. **Optional Regenerated Masks (from `Combine.Out`)**
   - **`Slope`** (`Min = 15°`, `Max = 40°`, `Falloff = 20%`) → **`Export`** (PNG 8-bit)
   - **`RockMap`** (or combine `Slope` + `Erosion2.Wear` + `Thermal.Deposits` via `Combine: Max`) → **`Export`** (PNG 8-bit)
   - **`Height`** (`Min = 8%`, `Max = 68%`) combined with inverted `Slope` (`< 24°`) and inverted `PathProtection` → **`Trees`** or **`Export`** (PNG 8-bit Forest Mask)
9. **`Unreal` (Primary Heightmap Output Node)**
   - Connect `Combine.Out` → **`Unreal.In`**.
   - **Resolution:** `1009 × 1009` (`Unreal 1K`)
   - **Format:** `PNG (16-bit)` (or `.r16` raw)
   - **Filename:** `ANKURA_Prologue_Heightmap_Gaea3_16bit.png`
10. Press **`Build` → `Start Build`** in Gaea 3's GUI menu (Community Edition uses the GUI Build command).

---

## 4. Reproducing or Tuning the Python Terrain

To regenerate or adjust parameters (e.g., tweak POI radii, stream path, or erosion strength) without touching Unreal Engine:

```powershell
python Documentation/Terrain/Prologue/generate_ankura_terrain.py
```

The script uses fixed random seed `SEED = 20260401` and writes all outputs deterministically into `Documentation/Terrain/Prologue/`.
