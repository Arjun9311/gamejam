# ANKURA — Complete Offline Local Backup Plan (Including Vendor Dependencies)

**Project:** AFTERFIST (*ANKURA — The Last Seed of Eternity*)  
**Purpose:** Maintain a complete, self-contained offline backup of the entire Unreal Engine 5.9 project — including the `~4.26 GB` of local Fab vendor packs excluded from public GitHub — without breaching Fab Standard redistribution rules or GitHub LFS quotas.

---

## 1. What Must Be Included in a Full Local Snapshot
Include the following project directories (`~4.50 GB` total, excluding regenerable caches):
- `AFTERFIST.uproject`
- `Config/`
- `Content/` *(includes `AFTERFIST/`, `Variant_Combat/`, `Characters/`, `Input/`, `__ExternalActors__/`, `__ExternalObjects__/`, and all 11 installed Fab vendor folders with their 2K texture caps and trunk-collision edits preserved!)*
- `Documentation/` *(canonical story, heightmaps, masks, Asset Register, Zoning Plan, Restoration Guide)*
- `Source/` *(if/when C++ source is added)*
- `.gitignore`, `.gitattributes`

**Exclude from local archive** (large regenerable editor caches):
- `DerivedDataCache/`, `Intermediate/`, `Saved/`, `Binaries/`, `.vs/`

---

## 2. Recommended Offline Backup Locations (3-2-1 Rule)
1. **Primary Working Copy:** `C:\Users\Sidharth Rathod\.gemini\antigravity\scratch\gamejam\Projects\AFTERFIST`
2. **Local External/Secondary Drive Snapshot:** e.g., `D:\Backups\AFTERFIST\AFTERFIST_Full_<YYYY-MM-DD>\` (or external USB SSD).
3. **Encrypted Private Cloud Archive (Optional):** Password-protected `.7z` / `.zip` stored in **private** personal cloud storage (Google Drive / OneDrive — never shared publicly, complying with Fab Standard EULA).

---

## 3. Repeatable PowerShell Local Backup Command (No Caches, Preserves Timestamps)
Run from any PowerShell window while Unreal Editor is closed or idle (all assets saved):

```powershell
$src = "C:\Users\Sidharth Rathod\.gemini\antigravity\scratch\gamejam\Projects\AFTERFIST"
$stamp = Get-Date -Format "yyyy-MM-dd_HHmm"
$dst = "D:\Backups\AFTERFIST\AFTERFIST_Full_$stamp"  # Change drive/path as needed

robocopy $src $dst /E /R:2 /W:2 /XD DerivedDataCache Intermediate Saved Binaries .git .vs
```

Optional SHA-256 verification manifest for critical authored & terrain files:
```powershell
Get-ChildItem "$dst\Content\AFTERFIST","$dst\Documentation" -Recurse -File |
    Get-FileHash -Algorithm SHA256 |
    Export-Csv "$dst\BACKUP_SHA256_MANIFEST.csv" -NoTypeInformation
```

---

## 4. Backup Cadence
- Create a fresh offline snapshot **after each approved milestone** (Phase 5.2 Sector 1, Sector 2, Sector 3, and Final `Lvl_Prologue`).
- Retain at least the **2 most recent milestone snapshots** offline alongside the curated GitHub checkpoints (`93af9f8`, `1a38b60`, Checkpoint #3+).
