# ANKURA — Environment Dependency Restoration Guide

**Project:** AFTERFIST (*ANKURA — The Last Seed of Eternity*)  
**Engine:** Unreal Engine 5.9 (`5.9.0-61469031`)  
**Purpose:** Step-by-step instructions to reconstruct the complete photorealistic Prologue environment from a fresh clone of `https://github.com/Arjun9311/gamejam.git` without violating Fab Standard redistribution rules or GitHub Free LFS storage limits.

---

## 1. Why Vendor Packs Are Excluded from Git
- `https://github.com/Arjun9311/gamejam.git` is a **public** GitHub repository.
- Ten of the eleven free Fab environment packs use the **Fab Standard License** (https://www.fab.com/eula), which prohibits uploading or redistributing raw third-party source assets in a public repository.
- All eleven vendor packs combined total **`~4.26 GB`**, exceeding GitHub Free's `1 GB` Git LFS storage/bandwidth quota.
- All AFTERFIST-authored assets (`Lvl_Prologue_Terrain_Test.umap`, `M_ANKURA_Prologue_Landscape.uasset`, `PCG_ANKURA_PrologueForest.uasset`, custom materials, and procedural basalt boulders) store only Unreal asset path references (`/Game/<VendorFolder>/...`) — zero third-party source files are embedded in Git.

---

## 2. Step-by-Step Restoration From a Fresh Clone

### Step 1 — Clone Repository & Pull Git LFS Assets
```powershell
git lfs install
git clone https://github.com/Arjun9311/gamejam.git
cd gamejam\Projects\AFTERFIST
git lfs pull
```

### Step 2 — Open Project in Unreal Engine 5.9 & Sign In to Fab
1. Open `AFTERFIST.uproject` in **Unreal Engine 5.9**.
2. Open the **Fab** plugin tab (`Window > Fab`) and sign in with your Epic Games account (accept the Fab EULA at https://www.fab.com/eula if prompted).
3. **Do NOT enable** Experimental Procedural Vegetation Editor or Experimental Nanite Foliage.

### Step 3 — Install Approved Free Fab Packs (Max 2 Concurrent Downloads)
Install each free listing below (`$0` total) using **Unreal Engine (`asset_pack`)** format into `Content/`. Keep original vendor folder names unchanged:

| Order | Asset Name | Creator | Exact Fab URL | Target UE Build | Expected Folder | License |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| 1 | **Realistic Mossy Rocky Grass PBR Material** | AL-HADIDI | https://www.fab.com/listings/eb3390a8-0f58-4d74-844a-a47a2c16bd29 | `UE_5.8` | `/Game/Realistic_Mossy_Rocky_Grass_PBR_Material` | Fab Standard Personal (Free) |
| 2 | **Sandy Nordic Forest Ground 03** | Mosaic Environments | https://www.fab.com/listings/bb7489fb-1789-4ad8-b395-970d9d4f7f43 | `UE_5.8` | `/Game/SandyForestGround03` | Fab Standard Personal/Pro (Free) |
| 3 | **Realistic Muddy Ground Texture with Pebbles and Grass** | AL-HADIDI | https://www.fab.com/listings/93d594e8-99f2-4ec6-8980-6135929338d8 | `UE_5.8` | `/Game/MuddyGroundPack` | Fab Standard Personal (Free) |
| 4 | **Dolomites — Free Mountain/Cliff Tileable Surface (8K)** | APEX Nature | https://www.fab.com/listings/a0b22e42-5c9a-4506-8ad7-bc14d5175578 | `UE_5.8` | `/Game/ApexNature` | Fab Standard Personal/Pro (Free) |
| 5 | **Ancient Pillars (NANITE)** | Nest | https://www.fab.com/listings/b5a2973a-90d1-40df-b8dd-0efbb2fd67ff | `UE_5.9` | `/Game/Ancient_Pillars` | Fab Standard Personal (Free) |
| 6 | **Temperate Vegetation: Fern Collection** | Project Nature | https://www.fab.com/listings/b778bd8f-524c-42b6-b60c-4caac59029c1 | `UE_5.4` | `/Game/PN_Fern` | Fab Standard Personal/Pro (Free) |
| 7 | **temperate Vegetation: optimized Grass Library** | Project Nature | https://www.fab.com/listings/8b68642e-35f4-438e-82b4-799fc2228303 | `UE_5.4` | `/Game/PN_GrassLibrary` | Fab Standard Personal/Pro (Free) |
| 8 | **Unreal Engine - Free Nanite Plants Tree Grass Shrub Sample Collection 3D model** | 3DGardenPlants | https://www.fab.com/listings/728a2a8b-9702-4525-afa5-b4a9b3fb636f | `UE_5.8` | `/Game/Nanite_Plants_Sample_Collection` | Fab Standard Personal/Pro (Free) |
| 9 | **Desktop Trees Pack 60 (PC/Console)** | Tree Master | https://www.fab.com/listings/43b47da3-b552-4b6f-9deb-d638c26d3021 | `UE_5.8` | `/Game/Desktop_Trees_60` | **CC-BY 4.0** (Free, Attribution Required) |
| 10 | **tropical Vegetation: Banana Plants** | Project Nature | https://www.fab.com/listings/9dfde0b8-807c-4390-96ae-afa6a95aa573 | `UE_5.4` | `/Game/PN_Banana` | Fab Standard Personal/Pro (Free) |
| 11 | **tropical Vegetation: Pandanus Plants** | Project Nature | https://www.fab.com/listings/55f17946-a4cf-4dac-955a-e97160600fe7 | `UE_5.4` | `/Game/PN_Pandanus` | Fab Standard Personal/Pro (Free) |

### Step 4 — Apply Lightweight Post-Import Performance Settings (Optional but Recommended)
1. **Non-Destructive 2K Texture Cap (`Max Texture Size = 2048`):** Apply on any 4K/8K textures inside `Realistic_Mossy_Rocky_Grass_PBR_Material`, `MuddyGroundPack`, `ApexNature/Dolomites/Surfaces/Cliff`, `Ancient_Pillars/Textures`, `PN_Fern/Textures` (`fern_01`, `fern_02`, `fern_05`), `Nanite_Plants_Sample_Collection/Textures` (bark), and `PN_Banana/Textures/MasterTextures`.
2. **Trunk-Only Collision & LODs on `Desktop_Trees_60`:** On `SM_Trees60_1`, `2`, `3`, `4`, `6`, `9`:
   - Generate 3 reduction LODs (`[0.50, 0.25, 0.12]`, yielding 4 LODs total).
   - Set Collision Complexity to `Use Complex Collision As Simple`, keep collision **enabled** on material section `0` (`M_Trees60_Trunk`), and **disable** collision on section `1` (`M_Trees60_Leaf`).

### Step 5 — Open Level & Verify
1. Restart Unreal Editor cleanly to flush import cache.
2. Open `/Game/AFTERFIST/Levels/Lvl_Prologue_Terrain_Test`.
3. Confirm `ANKURA_Prologue_Landscape` renders with `M_ANKURA_Prologue_Landscape` and `PCG_Prologue_RepresentativeForest_100m` displays all instanced foliage cleanly (click **Generate** on the PCG component if needed).

---

## 3. Mandatory Third-Party Attribution Notice
Preserve in shipping credits / `THIRD_PARTY_NOTICES.txt`:
> *"Desktop Trees Pack 60 (PC/Console)" by Tree Master (https://www.fab.com/listings/43b47da3-b552-4b6f-9deb-d638c26d3021), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).*
