# AFTERFIST (*ANKURA — The Last Seed of Eternity*) — Complete AI Project Handover

**Handover Date:** 2026-12-13  
**Transfer:** Antigravity → **Codex** (Technical Environment, PCG, Terrain, Story Architecture, Integration, Optimization & Git) + **AURA AI** (Character, Animation, Combat, Enemy AI, Wildlife & Gameplay)  
**Companion Ownership Charter:** `Documentation/AI_TASK_OWNERSHIP.md`

---

## 1. Project Location & Unreal Engine Version

- **Git Repository Root:** `C:\Users\Sidharth Rathod\.gemini\antigravity\scratch\gamejam`
- **Unreal Project Directory:** `C:\Users\Sidharth Rathod\.gemini\antigravity\scratch\gamejam\Projects\AFTERFIST`
- **Project File:** `Projects/AFTERFIST/AFTERFIST.uproject`
- **Unreal Engine Version:** `5.9.0-61469031+++UE5+Release-5.9` (`EngineAssociation: "5.9"`)
- **Engine Binaries:** `C:\Users\Sidharth Rathod\Epic Games\UE_5.9\Engine\Binaries\Win64`
- **Enabled Project Plugins (`AFTERFIST.uproject`):**
  - `ModelingToolsEditorMode` (Editor only)
  - `GameplayStateTree`
  - `ControlRig`
  - `FullBodyIK`
  - *(Engine/Editor plugins used without altering `.uproject`: `PCG`, `Water`, `Fab`, `ModelContextProtocol` / `All Toolsets`)*
- **Development Hardware Baseline:**
  - OS: Windows (PowerShell 5.1)
  - System RAM: `23.64 GB` total (`~6.9–7.5 GB` free during active PIE on a clean editor session)
  - GPU: `NVIDIA GeForce RTX 5050 Laptop GPU` (`8,151 MiB` VRAM; `~2.34–2.52 GB` free during PIE)
  - Storage: Single local volume `C:\` (`374.4 GB` free at handover; no external backup drive mounted)

---

## 2. Unreal MCP Connection Requirements & Configuration (Zero Secrets)

- **MCP Server Name:** `unreal-mcp` (provided by Unreal Editor 5.9's built-in MCP host while the editor is open on `AFTERFIST.uproject`).
- **Required Editor Plugins:** Under **Edit > Plugins**, keep **All Toolsets** / **Model Context Protocol** enabled. If `list_toolsets` stops showing actor/level/asset/PCG/material/Blueprint toolsets, re-enable All Toolsets and ask the user to restart the editor.
- **No Secrets Stored Here:** Never read, print, commit, or store Fab/Epic Games credentials, OAuth tokens, GitHub PATs, or MCP authentication tokens in repository files or logs. Fab authentication (`FabSignIn`) is strictly user-interactive in the system browser.
- **Required Session Rules for MCP Clients:**
  1. **Single-Agent Editor Lock:** Only **one** agent (Codex OR AURA AI) may access `unreal-mcp`, open levels, edit assets, or run PIE at any given time (see `Documentation/AI_TASK_OWNERSHIP.md`).
  2. **Python Scripting Prerequisite:** Call `editor_toolset.toolsets.python_scripting.PythonScriptingTools.read_me` once per conversation before invoking `execute_python`.
  3. **Process Safety:** Never close or restart the Unreal Editor programmatically unless explicitly authorized by the user (an agent running inside the editor panel terminates with the editor). Check `os.getpid()` inside `execute_python` to identify the active editor process.
  4. **Never Use `BlueprintDslToolset.Write`:** Strictly prohibited across the entire project.

---

## 3. Current Project Architecture

AFTERFIST combines an isolated **Combat Prototype** (`Variant_Combat`), a modular **DataTable-driven Story Framework** (`AFTERFIST/Story`), and a **1 km² Procedural Prologue Environment** (`AFTERFIST/Environment` + `Lvl_Prologue_Terrain_Test`):

- **Levels:**
  - `/Game/Variant_Combat/Lvl_Combat` — Verified combat sandbox (AURA-stabilized; **do not modify** during environment work).
  - `/Game/AFTERFIST/Levels/Lvl_StoryFramework_Test` — Verified story/HUD integration sandbox (exact single `WBP_CombatHUD` + story progression; **do not modify** during environment work).
  - `/Game/AFTERFIST/Levels/Lvl_Prologue_Terrain_Test` — Active isolated **Prologue terrain & Sector 1 environment test level** (non-World-Partitioned, level-specific GameMode override `BP_CombatGameMode`, preserves global startup maps).
  - `/Game/AFTERFIST/Levels/Lvl_Prologue` — Reserved earlier blockout shell (**do not build final cinematic Prologue here until all environment sectors are approved**).
- **Gameplay & Combat (`Variant_Combat`):** `BP_CombatCharacter`, `BP_CombatPlayerController`, `BP_CombatGameMode`, `BP_CombatEcho` (Echo Combat), `BP_CombatEnemy`, `BP_CombatAIController`, `BP_Combat_EnemySpawner`, `WBP_CombatHUD` (Health `10/10`, Stamina `100`, LMB Punch, RMB Charge, Shift Sprint, Alt Dodge, Q Block, MMB Lock-On).
- **Story & Prologue Framework (`AFTERFIST/Story`):** `BP_StoryGameInstance`, `BP_StoryGameMode`, `BP_StoryPlayerController`, `BP_StoryManager`, `BP_StorySaveGame`, `BP_PrologueDirector`, `BP_StoryCheckpoint`, `BP_StoryTrigger`, `BP_StoryInteractable` (`BPI_StoryInteraction`, `IA_StoryInteract`, `IMC_Story`), `BP_StoryChapterExit`, `NS_Seed_Awakening` VFX, canonical DataTable `DT_StoryChapters` (`ST_StoryChapter`, `ST_StoryDialogue`, `ST_StoryObjective`), and Story UI (`WBP_ChapterTitle`, `WBP_InteractionPrompt`, `WBP_StoryDialogue`, `WBP_StoryObjective`).
- **Environment & Terrain (`AFTERFIST/Environment`):** 16-bit `1009×1009` landscape (`ANKURA_Prologue_Landscape`), 5-layer PBR distance-blended material (`M_ANKURA_Prologue_Landscape`), UE 5.9 Hierarchical Partitioned PCG forest (`PCG_ANKURA_PrologueForest`), 4 original procedural mossy basalt boulders (`SM_ANKURA_MossyBoulder_01..04`), translucent emerald Sacred *Kund* water (`M_ANKURA_ForestWater`), weathered sandstone/wet-basin materials, and Indian mythological dawn lighting.

---

## 4. Canonical Story & Planning Documentation Paths

All relative to `Projects/AFTERFIST/`:

- **Canonical Illustrated Story:** `Documentation/ANKURA_Illustrated_Story.pdf`
- **Canonical World Map:** `Documentation/Ankura_ The Last Seed World Map.png`
- **Aaranya Concept Sheet:** `Documentation/References/Aaranya_ Eternal Creator Concept Sheet.png`
- **8-Chapter Master World Plan:** `Documentation/Terrain/ANKURA_Master_World_Plan.md`
- **8-Chapter Master Planning Map:** `Documentation/Terrain/ANKURA_Master_World_PlanningMap.png` (`generate_master_world_map.py`)
- **Prologue Terrain Generator & Specs:**
  - `Documentation/Terrain/Prologue/generate_ankura_terrain.py` (deterministic seed `20260401`)
  - `Documentation/Terrain/Prologue/Terrain_Import_Instructions.md`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_Heightmap_16bit.png` (genuine 16-bit grayscale PNG, `1009×1009`)
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_ForestMask.png`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_GrassMask.png`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_RockMask.png`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_SlopeMask.png`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_PathMask.png`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_PlanningMap.png`
  - `Documentation/Terrain/Prologue/ANKURA_Prologue_TerrainPreview.png`
- **Environment Governance & Restoration Docs:**
  - `Documentation/Environment/ANKURA_Asset_Register.md` (licensing & CC-BY 4.0 attribution)
  - `Documentation/Environment/ANKURA_Dependency_Restoration_Guide.md` (fresh-clone Fab restoration)
  - `Documentation/Environment/ANKURA_Local_Backup_Plan.md` (offline 3-2-1 backup procedure)
  - `Documentation/Environment/ANKURA_Prologue_Vegetation_Zoning_Plan.md` (10-zone 1 km² master plan)
  - `Documentation/Environment/GeneratedMeshes/SM_ANKURA_MossyBoulder_01..04.obj` (original procedural source meshes)

---

## 5. Completed Gameplay & Environment Systems

### Completed Gameplay Systems (AURA AI — Stabilized & Verified)
- Third-person combat locomotion (Walk, Sprint, Jump, Dodge, Lock-On, Light Punch, Charge Attack, Block) with stamina consumption/regeneration.
- Echo Combat (`BP_CombatEcho`), Enemy AI (`BP_CombatEnemy`, `BP_CombatAIController`, `BP_Combat_EnemySpawner`), and combat interactables.
- Story Framework (`BP_StoryManager`, `BP_PrologueDirector`, `DT_StoryChapters`, checkpoints, chapter exit, dialogue/objective/title UI, `NS_Seed_Awakening` Niagara VFX).
- Verified single `WBP_CombatHUD` rendering in both combat and story/terrain levels with zero Blueprint compile/runtime errors.

### Completed Environment Systems (Antigravity — Phases A–5.2 Verified)
- Procedural 8-chapter world plan and genuine 16-bit `1009×1009` Prologue terrain heightmap + 5 aligned weight masks.
- Landscape import into `Lvl_Prologue_Terrain_Test` with verified world dimensions (`1000 m × 1000 m × 150 m`), collision, and all 7 traced canonical POI markers (`P1`–`P7`).
- 4-material PBR landscape shader (`M_ANKURA_Prologue_Landscape`) with distance-based tiling, normal/roughness variation, 5 landscape masks, and Phase 5.2 soil-blended grass (`GrassSoilBlend = 0.42`, softened macro contrast `[0.78, 1.08]`, zero extra texture samplers).
- Acquisition and 2K-budget optimization of 11 free, legally licensed Fab packs (`4.16 GB` local, excluded from public Git).
- Ancient Indian-inspired **Ruined Shrine (`P2`)** stepped plinth, weathered sandstone pillars, and translucent emerald **Sacred *Kund*** water basin (`M_ANKURA_ForestWater`), plus **Spawn Sanctuary (`P1`)** stone waystones and framing boulders.
- UE 5.9 **Hierarchical Partitioned PCG (`HiGen` `Grid256/128/64`)** graph (`PCG_ANKURA_PrologueForest`) with deterministic seed `20260401`, spatial-noise grass/fern clumping, ray-tracing culling for ground cover, trunk-only tree collision, and `<= 62 m` corridor-weighted density.
- Controlled **Sector 1 (`SW Valley: P1 → P2 → P3 → P4`)** expansion (`67,500 m²`, `38` partition cells, `26,433` instances) verified via **zero-teleportation `299.91 m` continuous PIE foot traversal** (`8/8` waypoints, `0` stuck recoveries, combat tested in SW clearing).

---

## 6. Key Blueprint, Data, VFX, Material, PCG & Level Asset Paths

| Category | Exact Unreal Object Path |
| :--- | :--- |
| **Levels** | `/Game/AFTERFIST/Levels/Lvl_Prologue_Terrain_Test.Lvl_Prologue_Terrain_Test`<br>`/Game/AFTERFIST/Levels/Lvl_StoryFramework_Test.Lvl_StoryFramework_Test`<br>`/Game/Variant_Combat/Lvl_Combat.Lvl_Combat`<br>`/Game/AFTERFIST/Levels/Lvl_Prologue.Lvl_Prologue` |
| **Combat Blueprints & HUD** | `/Game/Variant_Combat/Blueprints/BP_CombatCharacter.BP_CombatCharacter`<br>`/Game/Variant_Combat/Blueprints/BP_CombatPlayerController.BP_CombatPlayerController`<br>`/Game/Variant_Combat/Blueprints/BP_CombatGameMode.BP_CombatGameMode`<br>`/Game/Variant_Combat/Blueprints/BP_CombatEcho.BP_CombatEcho`<br>`/Game/Variant_Combat/Blueprints/AI/BP_CombatEnemy.BP_CombatEnemy`<br>`/Game/Variant_Combat/Blueprints/AI/BP_CombatAIController.BP_CombatAIController`<br>`/Game/Variant_Combat/Blueprints/AI/BP_Combat_EnemySpawner.BP_Combat_EnemySpawner`<br>`/Game/Variant_Combat/UI/WBP_CombatHUD.WBP_CombatHUD` |
| **Story Framework & VFX** | `/Game/AFTERFIST/Story/Core/BP_StoryGameInstance.BP_StoryGameInstance`<br>`/Game/AFTERFIST/Story/Core/BP_StoryGameMode.BP_StoryGameMode`<br>`/Game/AFTERFIST/Story/Core/BP_StoryPlayerController.BP_StoryPlayerController`<br>`/Game/AFTERFIST/Story/Core/BP_StoryManager.BP_StoryManager`<br>`/Game/AFTERFIST/Story/Core/BP_StorySaveGame.BP_StorySaveGame`<br>`/Game/AFTERFIST/Story/Cinematics/BP_PrologueDirector.BP_PrologueDirector`<br>`/Game/AFTERFIST/Story/Cinematics/NS_Seed_Awakening.NS_Seed_Awakening`<br>`/Game/AFTERFIST/Story/Data/DT_StoryChapters.DT_StoryChapters`<br>`/Game/AFTERFIST/Story/Checkpoints/BP_StoryCheckpoint.BP_StoryCheckpoint`<br>`/Game/AFTERFIST/Story/Core/BP_StoryTrigger.BP_StoryTrigger`<br>`/Game/AFTERFIST/Story/Core/BP_StoryChapterExit.BP_StoryChapterExit`<br>`/Game/AFTERFIST/Story/Interaction/BP_StoryInteractable.BP_StoryInteractable` |
| **Landscape & PCG** | `/Game/AFTERFIST/Environment/Landscape/M_ANKURA_Prologue_Landscape.M_ANKURA_Prologue_Landscape`<br>`/Game/AFTERFIST/Environment/Landscape/LayerInfos/{Grass,ForestGround,Rock,DirtTrail,Slope}_LayerInfo`<br>`/Game/AFTERFIST/Environment/PCG/PCG_ANKURA_PrologueForest.PCG_ANKURA_PrologueForest` |
| **Authored Environment Materials & Meshes** | `/Game/AFTERFIST/Environment/Materials/M_ANKURA_ForestWater.M_ANKURA_ForestWater`<br>`/Game/AFTERFIST/Environment/Materials/M_ANKURA_MossyRock.M_ANKURA_MossyRock`<br>`/Game/AFTERFIST/Environment/Materials/M_ANKURA_SalCanopy_Leaf.M_ANKURA_SalCanopy_Leaf`<br>`/Game/AFTERFIST/Environment/Materials/MI_ANKURA_WeatheredSandstone.MI_ANKURA_WeatheredSandstone`<br>`/Game/AFTERFIST/Environment/Materials/MI_ANKURA_WetBasinStone.MI_ANKURA_WetBasinStone`<br>`/Game/AFTERFIST/Environment/Meshes/SM_ANKURA_MossyBoulder_01..04` |

---

## 7. Git Checkpoint History & Repository Policy

- **Remote:** `origin` → `https://github.com/Arjun9311/gamejam.git` (**PUBLIC repository** — branch `main`)
- **Git LFS:** Enabled for `.uasset`/`.umap` binaries (`~61–70 MB` total LFS footprint, safely under GitHub's `1 GB` Free LFS limit).
- **Verified Checkpoints (Chronological):**
  1. `1ff58c7` — `Initial commit: AFTERFIST Unreal Engine project`
  2. `93af9f8` — `AFTERFIST - Stable combat, story framework and ANKURA terrain preparation` *(Checkpoint #1)*
  3. `1a38b60` — `AFTERFIST - Prologue 1009x1009 16-bit landscape integration and verified test level` *(Checkpoint #2)*
  4. `4a193dd` — `AFTERFIST - Photorealistic Prologue environment and optimized representative PCG forest` *(Checkpoint #3: 21 curated authored files + `.gitignore` exclusions for all 11 Fab vendor packs)*
  5. **`489d62c`** — `AFTERFIST - Sector 1 environment expansion and hierarchical PCG validation` *(Checkpoint #4: `M_ANKURA_Prologue_Landscape`, `PCG_ANKURA_PrologueForest`, `Lvl_Prologue_Terrain_Test`)*
- **Vendor Exclusion Rule:** All 11 Fab vendor folders are explicitly excluded in root `.gitignore` (`Projects/AFTERFIST/Content/<VendorFolder>/`) to respect Fab Standard EULA and GitHub LFS limits. Never force-add (`git add -f`) vendor folders! Root `.gitignore` also retains `!Projects/AFTERFIST/Documentation/Environment/GeneratedMeshes/*.obj` so our 4 original procedural boulder `.obj` files stay tracked.

---

## 8. Fab Dependencies & Restoration Instructions

Full listing URLs, licenses, build targets, and setup steps live in:
- `Documentation/Environment/ANKURA_Asset_Register.md`
- `Documentation/Environment/ANKURA_Dependency_Restoration_Guide.md`
- `Documentation/Environment/ANKURA_Local_Backup_Plan.md`

**11 Installed Free Fab Packs (`4.16 GB` local total under `Projects/AFTERFIST/Content/`):**
1. `Realistic_Mossy_Rocky_Grass_PBR_Material` (Grass landscape layer)
2. `SandyForestGround03` (ForestGround landscape layer + Grass soil blend)
3. `MuddyGroundPack` (DirtTrail landscape layer)
4. `ApexNature` (Dolomites cliff surface + rock/boulder sample)
5. `Ancient_Pillars` (NANITE weathered columns for Ruined Shrine & Spawn Sanctuary)
6. `PN_Fern` (`Temperate Vegetation: Fern Collection`)
7. `PN_GrassLibrary` (`Temperate Vegetation: Optimized Grass Library`)
8. `Nanite_Plants_Sample_Collection` (`SM_3DGardenPlants_Free_Sample` Chaste Tree + `SM_Abelia_x_grandiflora`)
9. `Desktop_Trees_60` (**CC-BY 4.0** — mandatory attribution preserved in `ANKURA_Asset_Register.md` and `ANKURA_Dependency_Restoration_Guide.md`; `SM_Trees60_1,2,3,4,6,9` with trunk-only capsule collision & `M_ANKURA_SalCanopy_Leaf` override)
10. `PN_Banana` (`Tropical Vegetation: Banana Plants`)
11. `PN_Pandanus` (`Tropical Vegetation: Pandanus Plants`)

*Important:* Experimental Megaplants, Experimental Procedural Vegetation Editor, and Experimental Nanite Foliage were intentionally **excluded** and must remain disabled.

---

## 9. Landscape Dimensions, Scale & Coordinate Conventions

- **Actor:** `ANKURA_Prologue_Landscape` inside `/Game/AFTERFIST/Levels/Lvl_Prologue_Terrain_Test`
- **Heightmap Resolution:** `1009 × 1009` genuine 16-bit grayscale PNG (`ANKURA_Prologue_Heightmap_16bit.png`)
- **Topology:** `63 × 63` quads/section, `1 × 1` section/component, `16 × 16` components (`256` components total)
- **Transform Scale:** `X = 99.206349`, `Y = 99.206349`, `Z = 29.296875`
- **World Footprint:** `1,000 m × 1,000 m` (`X ∈ [0 .. 100,000] cm`, `Y ∈ [0 .. 100,000] cm`), Elevation Range `~0 – 150 m` (`Z ∈ [0 .. 15,000] cm`)
- **Orientation:** `+X = East`, `-Y = North`, `+Z = Up`
- **5 Aligned LayerInfos:** `Grass`, `ForestGround`, `Rock`, `DirtTrail`, `Slope` (all imported from `Documentation/Terrain/Prologue/ANKURA_Prologue_*Mask.png`; **do not alter heightmap or masks**).

---

## 10. All Seven Canonical POIs (Verified Traced World Coordinates, UE cm)

| # | Canonical Location | Actor Label | Traced Ground `(X, Y, Z)` cm | Notes |
| :-: | :--- | :--- | :---: | :--- |
| **P1** | Aaranya's Playable Spawn | `Marker_01_Aaranya_PlayableSpawn` / `PlayerStart_Aaranya` | `(20500.0, 77500.0, 1474.0)` | `PlayerStart_Aaranya` at `Z = 1589.0`, `Yaw = -45°`; Spawn Sanctuary stones & boulders surround clearing (`12.65 m` PCG tree clearance) |
| **P2** | Ruined Shrine & Sacred *Kund* | `Marker_02_RuinedShrine` / `Shrine_Plinth_Tier1` / `ShrineKund_BasinFloor` | `(36500.0, 60500.0, 1358.9)` | Shrine plinth `(35450, 59550, 1358.4)`, Sacred Kund `(34200, 59850, 1355.3)`; `13.6–16.3 m` PCG tree clearance |
| **P3** | Injured Bird | `Marker_03_InjuredBird` | `(40200.0, 58800.0, 1320.2)` | Quiet protected clearing east of Shrine (`12.79 m` tree clearance) |
| **P4** | Buried Seed | `Marker_04_BuriedSeed` | `(41500.0, 58200.0, 1320.8)` | Discovery pocket just east of `P3` (`13.50 m` tree clearance); Sector 1 ends cleanly past `P4` |
| **P5** | Golden Seed Awakening | `Marker_05_GoldenSeedAwakening` | `(54500.0, 53200.0, 1203.2)` | **Untouched (Sector 2):** MUST keep **`24 m` radius** completely open for `NS_Seed_Awakening` VFX & cinematic camera |
| **P6** | Checkpoint | `Marker_06_Checkpoint` | `(64500.0, 33200.0, 2248.7)` | **Untouched (Sector 3):** Highland pass rest terrace |
| **P7** | Forgotten Village Exit | `Marker_07_ForgottenVillageExit` | `(78800.0, 13200.0, 3332.5)` | **Untouched (Sector 3):** Northern mountain pass threshold toward Chapter 1 |

Additional Sector 1 Exclusion Marker: `CombatArena_SW_Exclusion` at `(29000.0, 73200.0, 1526.9)` (`StaticMeshActor`, hidden, `NoCollision`, tagged `ANKURA_PCG_Exclude`) — guarantees a `24.6 m` tree-free / `22.8 m` rock-free combat encounter arena along the SW canyon bend.

---

## 11. PCG Graph Configuration & Deterministic Seeds

- **Graph Asset:** `/Game/AFTERFIST/Environment/PCG/PCG_ANKURA_PrologueForest`
- **Deterministic Base Seed:** `20260401` (`Sample_Grass` seed `20260402`, `pointsPerSquaredMeter = 0.85`, `pointExtents = 45, 45, 35`)
- **UE 5.9 Hierarchical Generation (`HiGen`):** `use_hierarchical_generation = True`, `hi_gen_grid_size = PCGHiGenGrid.GRID256`, `use2d_grid = True`, `is_component_partitioned = True` on `PCG_Prologue_Sector1_SWValley`.
- **Three Native Power-of-2 Tiers (Counterpart to `200 m / 100 m / 50 m`):**

| HiGen Tier | Grid Size | Species / Meshes | Cull `(Start, End)` cm | Ray Tracing | Cast Shadow | Collision | Mask & Filter Rules |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **Tier 1 (`Grid_Macro_256m`)** | `256 m` | Sal Trees (`SM_Trees60_1,2,3,4,6,9`) | `(0, 0)` | `True` | `True` | `BlockAll` (trunk capsule) | `DirtTrail < 0.04`, `Rock < 0.22`, `Slope < 0.34`, `ExcludeDist > 1220` |
| **Tier 1 (`Grid_Macro_256m`)** | `256 m` | Mossy Boulders (`SM_ANKURA_MossyBoulder_01..04`) | `(0, 0)` | `True` | `True` | `BlockAll` (4-hull convex) | `DirtTrail < 0.03`, `Slope < 0.50`, `ExcludeDist > 750` |
| **Tier 2 (`Grid_Understory_128m`)** | `128 m` | Chaste Tree, Wild Banana (`banana_01_04, 02_05`), Pandanus (`bigplant_02, 03`) | `(18000, 24000)` | `True` | `True` | `NoCollision` | `DirtTrail < 0.06`, `Rock < 0.30`, `Slope < 0.38`, `ExcludeDist > 780` |
| **Tier 2 (`Grid_Understory_128m`)** | `128 m` | Abelia Shrub (`SM_Abelia_x_grandiflora`) | `(11000, 15500)` | `False` | `False` | `NoCollision` | Same understory branch |
| **Tier 3 (`Grid_Ground_64m`)** | `64 m` | Clumped Ferns (`fern_01_01, 02_02, 05_01`) | `(6000, 9500)` | `False` | `False` | `NoCollision` | `DirtTrail < 0.08`, `Rock < 0.35`, `Slope < 0.42`, `ExcludeDist > 580`, Clump `> 0.38`, **`CorridorDist <= 6200`** |
| **Tier 3 (`Grid_Ground_64m`)** | `64 m` | Clumped Grass (`grass_01_01, 02_02, 03_01`) | `(3800, 6500)` | `False` | `False` | `NoCollision` | `DirtTrail < 0.08`, `Grass > 0.25`, `Slope < 0.38`, `ExcludeDist > 560`, Clump `> 0.30`, **`CorridorDist <= 6200`** |

- **Corridor-Weighting Implementation:** `GetCorridorPoints` (`Get Actor Data`, `ByTag = ANKURA_PCG_Corridor`, `bSelectMultiple = True`, `bMergeSinglePointData = True`) reads 16 `TargetPoint` breadcrumbs (`Corridor_S1_01..16`, Outliner folder `ANKURA_PCG_Corridor`) spaced every `~20 m` along `P1 → P4`. Verified actual max ground-cover distance: `61.91 m` (grass) / `61.26 m` (ferns).

---

## 12. Sector 1 Boundaries & Verified Instance Counts

- **Volume Actor:** `PCG_Prologue_Sector1_SWValley` (Location `(31000, 68000, 2200)`, Scale `(135, 125, 22)`)
- **World Bounds:** `X ∈ [17,500 .. 44,500]` cm (`270 m`), `Y ∈ [55,500 .. 80,500]` cm (`250 m`), `Z ∈ [0 .. 4,400]` cm (`44 m`)
- **Area:** **`67,500 m²`** (`6.75%` of the `1 km²` landscape — strictly Sector 1 ONLY)
- **Partitioned Cells:** **`38`** `PCGPartitionActor` actors (zero-duplicate `cleanup(True)` + regenerate verified)
- **Exact Total Instances:** **`26,433`**
  - **Sal Canopy Trees:** `445` (`SM_Trees60_1..9`)
  - **Mossy Basalt Boulders:** `276` (`SM_ANKURA_MossyBoulder_01..04`)
  - **Indian Understory & Shrubs:** `1,718` (Chaste Tree, Abelia, Banana, Pandanus)
  - **Corridor-Weighted Ferns:** `9,704` (`fern_01_01`, `fern_02_02`, `fern_05_01`)
  - **Corridor-Weighted Grass:** `14,290` (`grass_01_01`, `grass_02_02`, `grass_03_01`)

---

## 13. Remaining Sector 2 & Sector 3 Implementation Plans

*(Do NOT begin Sector 2 without user approval; follow `Documentation/Environment/ANKURA_Prologue_Vegetation_Zoning_Plan.md`.)*

### Sector 2 — Central Valley (`P4 → P5` Golden Seed Awakening Amphitheater + Creek Basin)
- **Proposed Bounds:** Extend volume/add Sector 2 partitioned volume covering `X ∈ [42,000 .. 64,000]` cm, `Y ∈ [44,000 .. 63,000]` cm (`~220 m × 190 m`), keeping `P6` & `P7` for Sector 3.
- **Pre-Expansion Draw-Call Trim (Recommended):** Tighten grass end-cull `6500 → 5200 cm` and fern end-cull `9500 → 7800 cm` so Render Thread stays `< 16 ms` as total active cells increase.
- **Mandatory `P5` Amphitheater Exclusion:** Place/enforce a **`24 m` clear exclusion radius** around `Marker_05_GoldenSeedAwakening` `(54500, 53200)` (e.g., 4–6 hidden `StaticMeshActor` ring markers or dedicated `2400 cm` filter) so `NS_Seed_Awakening` VFX and cinematic framing remain 100% unobstructed.
- **Corridor & Stream Breadcrumbs:** Add `Corridor_S2_*` breadcrumbs along `P4 → P5` + central creek route, and optionally add a second SW-to-Central combat clearing (`P4–P5` pocket) + lightweight prototype stream using `M_ANKURA_ForestWater`.
- **Gate:** Run a continuous zero-teleport `P1 → P5` PIE traversal benchmark before requesting Sector 3 approval.

### Sector 3 — Northern Pass (`P5 → P6` Checkpoint → `P7` Forgotten Village Exit + Outer Silhouette Ridges)
- **Proposed Bounds:** Cover `P5 → P6 (64500, 33200) → P7 (78800, 13200)` plus non-playable vista ridges.
- **Highland Transition:** Lower tree density on upper pass (`0.004/m²`), emphasize mossy boulders & highland grass along `Corridor_S3_*`, frame `P6` Checkpoint cairn and `P7` ancient stone mountain gateway.
- **Outer Rim Silhouette Tier:** Canopy-only + ridge rocks (`0` grass, `0` ferns, `0` shrubs, `NoCollision`, `RT = False`) for visible background mountains only.
- **Gate:** Full `P1 → P7` continuous PIE traversal benchmark, memory/VRAM audit, and visual approval before assembling final `/Game/AFTERFIST/Levels/Lvl_Prologue`.

---

## 14. Performance Measurements & Known Bottlenecks

All tests run at identical `1029 × 795`, All-Epic scalability (`sg.* = 3`), `frame_rate_limit = 0.0`, on `RTX 5050 Laptop (8 GB)` / `23.64 GB RAM`:

| Run | Instances | Avg FPS (ms) | 1% Low FPS (`p99`) | Max Spike | Avg GPU ms | Avg Game ms | Avg Render ms | Draw Calls | Active RT | RAM (Used/Free) | VRAM (Used/Free) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Phase 5.1 Pre-HiGen (`100×100 m`)** | `11,799` | `52.7` (`19.44`) | — | `24.55 ms` | `14.68` | `16.17` | `16.50` | `1,083` | `584–595` | `5.82 / 6.44 GB` | `5,390 / 2,521 MiB` |
| **Phase 5.2 Rep. Forest (`61.1s`, `196.4m`)** | `9,703` | **`54.5`** (`18.35`) | **`38.1`** (`26.25`) | `30.14 ms` | **`13.02`** | `17.13` | `15.02` | `465–1,641` | `564–587` | `3.09 / 7.54 GB` | `5,543 / 2,368 MiB` |
| **Phase 5.2 Sector 1 (`58.4s`, `299.9m` `P1→P4`)** | `26,433` | **`50.2`** (`19.92`) | `25.4` (`39.38`) | `39.71 ms` | **`13.31`** | `20.71` | `16.91` | `1,347–1,450` | `799` (`2,156` tot) | `3.22 / 6.96 GB` | `5,568 / 2,343 MiB` |

### Known Bottlenecks
1. **Editor-Hosted PIE GameThread (`17–20.7 ms`):** In-viewport PIE ticks Editor Slate UI alongside gameplay. GPU time (`13.0–13.3 ms`) already has `3.3+ ms` headroom under 60 FPS (`16.67 ms`); standalone/packaged runs will gain significant CPU headroom.
2. **Render Thread & Draw Calls (`16.91 ms`, `1,347–1,450` draw calls):** Partitioning multiplies active ISMC batches (`22` mesh types × visible `Grid64`/`Grid128` cells). Tightening grass/fern end-cull radii (`52 m` / `78 m`) before Sector 2 is strongly advised.
3. **8 GB VRAM & 23.64 GB RAM Envelope:** Currently healthy (`2.34 GB` VRAM free, `6.96 GB` RAM free), but importing unoptimized 4K packs or enabling experimental Nanite foliage will rapidly exhaust VRAM. Keep `2K` texture caps on all new environment textures.

---

## 15. Protected Assets & Prohibited Operations

### Protected Assets (Do NOT Modify Without Explicit User Authorization)
- Combat: `BP_CombatCharacter`, `BP_CombatPlayerController`, `BP_CombatGameMode`, `BP_CombatEcho`, `BP_CombatEnemy`, `BP_CombatAIController`, `WBP_CombatHUD`, `Lvl_Combat`.
- Story & VFX: `BP_StoryGameInstance`, `BP_StoryGameMode`, `BP_StoryPlayerController`, `BP_StoryManager`, `BP_PrologueDirector`, `DT_StoryChapters`, `NS_Seed_Awakening`, `Lvl_StoryFramework_Test`.
- Terrain Source & Config: `Documentation/Terrain/Prologue/ANKURA_Prologue_Heightmap_16bit.png`, all 5 `*Mask.png` files, all 7 canonical POI coordinates, global `DefaultEngine.ini` rendering settings, global startup maps, and global GameMode.

### Strictly Prohibited Operations
- **NEVER** call `BlueprintDslToolset.Write`.
- **NEVER** run broad UObject enumerations across the whole engine.
- **NEVER** stage or push any of the 11 Fab vendor folders to public GitHub or change repository visibility.
- **NEVER** enable experimental plugins (`Procedural Vegetation Editor`, `Nanite Foliage`) or purchase paid assets.
- **NEVER** perform destructive Git resets (`git reset --hard`) or discard uncommitted work from the other agent.
- **NEVER** run Codex and AURA AI against Unreal Editor simultaneously.

---

## 16. Remaining Tasks in Priority Order

1. **Offline Full Backup (User Action Required):** Connect external/secondary drive (e.g., `D:\` or USB SSD) and execute `Documentation/Environment/ANKURA_Local_Backup_Plan.md` (`~4.5 GB` full snapshot including the `4.16 GB` Fab vendor packs).
2. **Commit Handover Docs (Optional Quick Git Commit — Codex):** Commit `Documentation/AI_HANDOVER.md` and `Documentation/AI_TASK_OWNERSHIP.md` once reviewed by the user.
3. **AURA AI Gameplay Track (Exclusive Editor Window):** Character/Aaranya model & animation integration, Echo/enemy AI polish, injured bird / wildlife prototypes, and combat tuning inside `Lvl_Combat` / `Variant_Combat`.
4. **Codex Environment Track — Sector 2 (`P4 → P5`, After Approval):** Tighten grass/fern cull distances, expand Sector 2 with `24 m` `P5` Golden Seed amphitheater clearance + creek foliage/stream, and run continuous `P1 → P5` traversal validation.
5. **Codex Environment Track — Sector 3 (`P5 → P6 → P7`, After Approval):** Highland pass vegetation, Checkpoint cairn & Forgotten Village gateway blockout, outer silhouette rim, and full `P1 → P7` continuous traversal validation.
6. **Final Prologue Assembly & Integration (Codex + AURA Sequential Handoff):** Promote validated `Lvl_Prologue_Terrain_Test` environment into final `Lvl_Prologue`, wire `BP_PrologueDirector` / `BP_StoryTrigger` / `NS_Seed_Awakening` / `BP_StoryCheckpoint` / `BP_StoryChapterExit` / wildlife & combat encounters, hide temporary white `Marker_01..07` beacons, and run end-to-end Prologue playthrough verification.

---

## 17. Known Crashes, Engine Pitfalls & Prevention

1. **Memory Exhaustion / Editor Instability After Heavy Shader Compiles:** Repeated material/Fab imports previously drove free RAM down to `3.05 GB`. **Prevention:** Save all packages, stop PIE, and ask the user for a clean Unreal Editor restart whenever free system RAM drops below `4.0 GB`.
2. **UE 5.9 `PCGDataFromActor` Ignores `TargetPoint` When Cached on Existing Node:** Adding a `TargetPoint` with `ANKURA_PCG_Exclude` to an existing `Get Actor Data` node was skipped until replaced with a hidden, `NoCollision` `StaticMeshActor` (matching `Marker_01..07`) + `pcg_comp.cleanup(True)` + `notify_properties_changed_from_blueprint()`. **Prevention:** Always use hidden `NoCollision` `StaticMeshActor`s for `ANKURA_PCG_Exclude` volumes/markers and verify clearance distances programmatically after regeneration.
3. **PCG `EditCondition` Two-Step Property Rule:** `Filter Attribute Elements` (`bUseConstantThreshold` → `attributeTypes`) and `Get Actor Data` (`mode = "GetSinglePoint"` → `bMergeSinglePointData = True`) reject dependent fields if sent in the same `AddNode` JSON. **Prevention:** Set the gating flag in `AddNode`, then set the gated property in a follow-up `UpdateNode`.
4. **Python `unreal.Rotator` Positional Argument Trap:** `unreal.Rotator(a, b, c)` is `(roll, pitch, yaw)` — NOT `(pitch, yaw, roll)`! **Prevention:** Always pass explicit keyword arguments: `unreal.Rotator(roll=0.0, pitch=-6.0, yaw=target_yaw)`.
5. **BC5 vs AutoDXT Normal Map Mismatch (Water Material):** `/Water/Textures/Normals/T_Water_TilingNormal_With_Height_02_Softened` is `TFO_AutoDXT` (fails BC5 normal sampler). **Prevention:** Keep `/Water/Textures/Foam/T_WaterFlow_01_Foam_Tiled_N` (`TFO_BC5`) in `M_ANKURA_ForestWater`.
6. **UE 5.9 `EPCGHiGenGrid` Power-of-2 Enum Names:** Grid sizes must be powers of 2 (`Grid32`, `Grid64`, `Grid128`, `Grid256`, `Grid512`), not arbitrary `50/100/200`. Use `is_component_partitioned` (not `is_partitioned`) on `UPCGComponent`.
7. **Protected `Material.expressions` & `MaterialToolset` Arg Names:** Do not read `mat.get_editor_property('expressions')` in Python; use `EditorToolset.MaterialToolset` (`GetPropertyInput`, `GetExpressionInputs`, `AddExpression` with `x`/`y`, `ConnectExpressions` without `materialOrFunction`, `DeleteUnusedExpressions` with `material=mat`, `Recompile`).
8. **PIE Viewport Capture Content Drawer Overlay:** If the bottom Content Drawer obscures `WBP_CombatHUD` during `CaptureGameViewport`, dismiss it first via `SlateInspectorToolset.PressKey("Ctrl+SpaceBar")`.
9. **Parallel `CaptureEditorViewport` Calls:** Firing multiple `CaptureEditorViewport` calls concurrently can fail with *"viewport is in a background tab"*. **Prevention:** Run viewport captures sequentially.

---

## 18. Exact Instructions for Continuing Development

### For Codex (Environment, PCG, Terrain, Story Architecture, Integration, Optimization & Git)
1. Confirm AURA AI is **not** running Unreal Editor operations and confirm `IsPIERunning == false`.
2. Read `Documentation/AI_TASK_OWNERSHIP.md` and `Documentation/Environment/ANKURA_Prologue_Vegetation_Zoning_Plan.md`.
3. Verify `git status` is clean at Checkpoint #4 (`489d62c`) and never stage any of the 11 ignored Fab vendor folders.
4. Wait for explicit user approval before committing handover docs or starting Sector 2.
5. Whenever modifying `PCG_ANKURA_PrologueForest`, always verify zero-duplicate regeneration (`cleanup(True)` → regenerate → exact instance count match), audit POI clearance distances, and run a continuous zero-teleport PIE traversal benchmark.
6. Before releasing the editor back to AURA AI: stop PIE, save all dirty maps/content (`dirty_maps == []`, `dirty_content == []`), and report exact modified files.

### For AURA AI (Character, Animation, Combat, Enemy AI, Wildlife & Gameplay)
1. Confirm Codex is **not** accessing Unreal Editor and `IsPIERunning == false`.
2. Do all combat/character/AI/wildlife work inside `/Game/Variant_Combat/`, `/Game/Characters/`, or dedicated gameplay Blueprints/levels — do **not** modify `M_ANKURA_Prologue_Landscape`, `PCG_ANKURA_PrologueForest`, `Lvl_Prologue_Terrain_Test` landscape/PCG actors, or `.gitignore` without coordinating via the user.
3. Preserve `WBP_CombatHUD` single-instance spawning across both `Lvl_Combat` and `Lvl_StoryFramework_Test` / `Lvl_Prologue_Terrain_Test`.
4. Before releasing the editor back to Codex: compile and save all modified Blueprints (zero errors/warnings), stop PIE, verify `dirty_maps == []` and `dirty_content == []`, and hand off a concise change list to the user.
