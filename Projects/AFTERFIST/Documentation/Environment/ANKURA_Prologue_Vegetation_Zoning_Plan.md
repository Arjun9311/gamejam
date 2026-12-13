# ANKURA — Prologue Full-Landscape Vegetation Zoning & PCG Partitioning Plan

**Project:** AFTERFIST (*ANKURA — The Last Seed of Eternity*)  
**Target Level:** `/Game/AFTERFIST/Levels/Lvl_Prologue_Terrain_Test` (`1,000 m × 1,000 m`, `1009 × 1009` 16-bit heightmap, `0–150 m` elevation)  
**Status:** **PROPOSED PLAN ONLY — Full landscape expansion NOT YET GENERATED (pending visual & architectural approval).**  
**Deterministic Base Seed:** `20260401`  
**Measured Hardware Target:** `23.64 GB` System RAM, `NVIDIA GeForce RTX 5050 Laptop GPU` (`8,151 MiB` VRAM), All-Epic Scalability (`3`), Target `60 FPS` (`16.67 ms`).

---

## 1. Extrapolation Risk & Why Partitioned Hierarchical PCG Is Mandatory

From our verified `100 m × 100 m` (`10,000 m²`, 1% of the 1 km² map) Phase 5.1 optimized representative forest:
- **100 m × 100 m footprint:** `11,860` total instances (`100` canopy trees, `58` boulders, `302` understory trees/bananas/pandanus, `96` shrubs, `3,720` ferns, `7,584` grass tufts), `22` ISM components, `~595` active RT instances, `~5.82 GB` Editor RAM / `5,390 MiB` VRAM during PIE.
- **Naive 100× Unpartitioned Expansion Warning:** Naively scaling `11,860` instances across all `1,000,000 m²` in a single unpartitioned `PCGVolume` would generate `~700,000+` instances (even after rocky/slope masks), spiking transform memory, CPU culling overhead, and editor RAM past our `23.64 GB` / `8 GB VRAM` envelope.
- **Solution — Zoned Density + UE 5.9 PCG Hierarchical Generation (`HiGen`) & Partitioning:**
  - Enable **PCG Partitioning (`bIsPartitioned = True`) + Hierarchical Generation** inside `PCG_ANKURA_PrologueForest` (or zoned sub-volumes along the playable valley corridor) with 3 grid tiers:
    - **Tier 1 (`200 m` Grid — Macro Silhouette):** Towering Sal Canopy Trees & Large Mossy Basalt Boulders (always visible across the 1 km valley; `CastShadow=True`, `visible_in_ray_tracing=True`, `BlockAll` trunk/convex collision).
    - **Tier 2 (`100 m` Grid — Mid-Range Understory):** Indian Chaste Tree, Wild Banana, Pandanus, and Forest Shrubs (`cull 180–240 m` for tall silhouettes, `110–155 m` for shrubs, `NoCollision`).
    - **Tier 3 (`50 m` Runtime / Streaming Grid — Local Ground Cover):** Ferns (`cull 60–95 m`) and Meadow Grass (`cull 38–65 m`), **`visible_in_ray_tracing = False`**, **`cast_shadow = False`**, **`NoCollision`**, generated **only inside playable/visible valley cells (`<= 95 m` from the pilgrim corridor & viewpoints)** — never wasted on unreachable outer mountain rim backsides!

---

## 2. Ten-Zone Prologue Landscape Vegetation Plan (`1,000,000 m²` Total)

| Zone | Approx. Area (`m²`) | Landscape Mask & Slope Rules | Species Mix & Density | Est. Instances | RT Visible | Collision |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: |
| **1. Dense Sacred Forest Zones** *(SW approach valley, NW/W wooded hollow, mid-valley forested spurs)* | `220,000 m²` (22%) | `ForestGround > 0.35`, `DirtTrail < 0.04`, `Slope < 0.34`, `ExcludeDist > 12 m` | Sal canopy (`0.014/m²`), Chaste/Banana/Pandanus (`0.028/m²`), Spatial-Noise clumped Ferns (`0.22/m²` near playable corridor only), Mossy Boulders (`0.006/m²`) | `~3,080` trees, `~6,160` understory, `~18,000` ferns *(corridor-weighted)*, `~1,320` boulders | Trees & boulders only (`~4,400`) | Trunk & boulders `BlockAll`; understory/ferns `NoCollision` |
| **2. Sparse Woodland & Transition Slopes** *(upper valley flanks, eastern foothills, ridge shoulders)* | `195,000 m²` (19.5%) | `0.15 < ForestGround <= 0.35`, `Grass > 0.25`, `Slope < 0.36` | Widely spaced Sal canopy (`0.005/m²`), Abelia/Chaste shrubs (`0.014/m²`), sweeping clumped Grass (`0.40/m²` near playable corridor), scattered Boulders (`0.004/m²`) | `~975` trees, `~2,730` shrubs, `~22,000` grass *(corridor-weighted)*, `~780` boulders | Trees & boulders only (`~1,755`) | Trunk & boulders `BlockAll` |
| **3. Rocky Mountain Slopes & Outer Rim** *(steep natural perimeter ridges, `Slope >= 0.36` or `Rock > 0.35`)* | `345,000 m²` (34.5%) | `Rock > 0.35` OR `Slope >= 0.36` | **Zero canopy trees on sheer cliffs**; sparse weathered Basalt Boulders & crag outcrops (`0.003/m²`), zero dense grass/ferns on steep stone | `~1,035` boulders | Boulders only (`~1,035`) | `BlockAll` (natural boundary) |
| **4. Sacred Clearings** *(`P1` Aaranya Spawn Cove, `P3/P4` Bird & Seed Apron, `P5` Golden Seed Awakening Amphitheater)* | `28,000 m²` (2.8%) | `ExcludeDist < 12–26 m` around `P1`, `P3`, `P4`, `P5` | Open grass/moss amphitheater centers (`P5` keeps `24 m` radius completely clear for `NS_Seed_Awakening` VFX & cinematic framing); perimeter ring of framing Sal trees, Chaste trees & mossy boulders | `~45` framing trees, `~65` boulders, `~2,800` rim ferns/grass | Framing trees & boulders (`~110`) | Framing props `BlockAll`; open centers unobstructed |
| **5. Pilgrim Pathways** *(canonical S-curved trail `P1 → P2 → P3/P4 → P5 → P6 → P7`)* | `42,000 m²` (4.2%) | `DirtTrail >= 0.04` | **100% unobstructed walkable dirt trail** (`0` trees, `0` boulders, `0` shrubs on path); soft grass/fern border feathering only where `0.04 <= DirtTrail < 0.10` | `~0` on trail (`~1,500` soft edge grass tufts) | `0` | 100% clear traversal |
| **6. Streamside & Sacred *Kund* Vegetation** *(NW drainage ravine, `P2` Sacred Kund banks, SE valley creek route)* | `35,000 m²` (3.5%) | Moisture corridor along valley creek bed & `P2` Kund outer rim (`ExcludeDist > 5.8 m` from water plane) | Concentrated **Wild Indian Banana (`PN_Banana`)**, **Tropical Pandanus (*Kewda*)**, lush Ferns, fallen banana leaves, and wet mossy stream-bank boulders | `~420` Banana/Pandanus, `~3,600` lush ferns, `~260` bank boulders | Boulders & tall tropicals (`~680`) | Bank boulders `BlockAll`; plants `NoCollision` |
| **7. Combat Encounter Spaces** *(flat valley pockets off the trail between `P1–P2`, `P4–P5`, and `P5–P6`)* | `30,000 m²` (3.0%) | Flat playable terraces (`Slope < 12°`, `16–22 m` clear arena diameter) | Clear circular combat arenas (`0` blocking trunks/rocks inside fighting ring) ringed by sightline-framing mossy boulders & canopy silhouettes for clear camera readability | `~60` perimeter boulders, `~1,800` low edge grass (`NoCollision`) | Perimeter boulders (`~60`) | Clear interior; solid outer cover |
| **8. Ruined Shrine Surroundings (`P2`)** *(already built & validated in 100m prototype)* | `15,000 m²` (1.5%) | `P2` terrace `(36500, 60500)` & Sacred Kund `(34200, 59850)` | Preserved verbatim from approved Phase 5.1 prototype (`ExcludeDist > 7.8 m` shrubs, `> 12.2 m` canopy trees, clear sightline across stepped sandstone shrine & emerald Kund) | Included in prototype (`~1,800` local plants) | Canopy + Kund props (`~120`) | Shrine & boulders `BlockAll` |
| **9. Checkpoint (`P6`) & Forgotten Village Exit (`P7`)** *(northern pass climb & Chapter 01 threshold)* | `25,000 m²` (2.5%) | `P6 (64500, 33200)` & `P7 (78800, 13200)` pass terraces | Wind-swept highland pass transition: sparser wind-twisted trees (`0.004/m²`), prominent mossy boulders, highland grass tufts, and clear lantern-cairn / ancient gateway framing | `~100` pass trees, `~180` pass boulders, `~3,200` highland grass | Trees & boulders (`~280`) | Pass boulders & gateway `BlockAll` |
| **10. Outer Non-Playable Background Rim (Distance-Culled Silhouette Zone)** *(beyond `150 m` from playable corridor)* | `65,000 m²` (6.5%) | Outer vista ridges visible from `P1`, `P2`, `P5`, `P6` | **Canopy-silhouette-only tier (`0` grass, `0` ferns, `0` shrubs!)**: low-density Sal canopy (`0.004/m²`) + macro rock outcrops (`0.002/m²`) using LOD2–LOD3 silhouettes only | `~260` distant trees, `~130` ridge rocks | `0` *(beyond RT distance)* | `NoCollision` (non-playable rim) |

---

## 3. Full-Prologue Resource & Performance Budget Estimate

| Metric | Phase 5.1 Verified (`100 m × 100 m`) | Proposed Full Prologue (`1 km × 1 km` Partitioned + Corridor-Weighted) | Budget Strategy & Safety Margin |
| :--- | :---: | :---: | :--- |
| **Total Placed Instances (World)** | `11,860` | **`~68,500–74,000`** *(~`4,500` trees, `~9,400` understory, `~3,800` boulders, `~51,000–56,000` corridor ferns/grass)* | Corridor-weighted ground cover avoids `~600k` wasted instances on distant mountains |
| **Active Rendered Instances (Per Frame)** | `~6,000–11,860` | **`~10,000–15,000`** *(hard-capped by `38–65 m` grass & `60–95 m` fern cull radii!)* | Virtually identical active pixel/triangle load to the approved `100 m × 100 m` prototype |
| **Active Ray-Tracing Instances** | `584–595` | **`~1,200–1,800`** *(grass/ferns/shrubs stay `RT = False`; distant trees culled by Lumen RT radius)* | Well under `RTX 5050` RT budget (`< 2,000` active TLAS entries) |
| **Estimated Draw Calls (`STAT_MeshDrawCalls`)** | `1,083` avg | **`~1,400–1,900`** *(22 ISM types × active 100m/50m PCG cells)* | Kept bounded via 3-species grass/fern consolidation & `HiGen` grid partitioning |
| **Estimated System RAM (PIE)** | `5.82 GB` used (`6.44 GB` free) | **`~6.4–7.1 GB` used (`5.0+ GB` free)** | Zero new texture packs required — reuses the exact 2K-capped textures already loaded |
| **Estimated GPU VRAM (`RTX 5050 8 GB`)** | `5,390 MiB` used (`2,521 MiB` free) | **`~5,600–6,000 MiB` used (`2,000+ MiB` free)** | Instance buffers add only `~12–18 MB` VRAM for 70k transforms (`64–80 B/instance`) |
| **Target Sustained Gameplay FPS** | `52.7 avg` / `60.0 peak` | **`55–60 FPS`** *(add `PCG` `HiGen` 50m/100m cells + slightly tighten grass fade `32–52 m` on expansion)* | Smooth streaming without teleport-style spikes |

---

## 4. Recommended Implementation Sequence (After User Approval)
1. Enable **PCG Partitioning (`bIsPartitioned = True`)** and **Hierarchical Generation (`HiGen`)** on `PCG_ANKURA_PrologueForest` (`200 m` trees/boulders, `100 m` understory/tropicals, `50 m` grass/ferns).
2. Add a **Playable-Corridor Spline Distance Filter** (derived from canonical `PATH_WAYPOINTS` & `STREAM_WAYPOINTS`) so Tier 3 grass/ferns only generate within `110 m` of the playable trail, clearings, and creek — keeping total world instances under `~75,000`.
3. Roll out in **3 progressive valley sectors** with live sustained-sprint PIE benchmarks after each sector:
   - **Sector 1:** `P1` Spawn Cove → `P2` Ruined Shrine → `P3/P4` Bird & Seed (`SW Valley`)
   - **Sector 2:** `P4` → `P5` Golden Seed Awakening Amphitheater + Creek Basin (`Central Valley`)
   - **Sector 3:** `P5` → `P6` Checkpoint → `P7` Forgotten Village Exit + Outer Silhouette Ridges (`Northern Pass`)
