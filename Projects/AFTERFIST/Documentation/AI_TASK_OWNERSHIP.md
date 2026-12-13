# AFTERFIST — Multi-Agent Task Ownership & Editor Control Charter

**Effective Date:** 2026-12-13  
**Active Agents:** **Codex** & **AURA AI** *(Antigravity retired after Git Checkpoint #4 `489d62c`)*  
**Core Rule:** **ONLY ONE AGENT MAY CONTROL UNREAL EDITOR OR RUN PIE AT ANY TIME.**

---

## 1. Domain Ownership Matrix

| Agent | Owned Domains & Responsibilities | Primary Asset / Folder Scope |
| :--- | :--- | :--- |
| **Codex** | • Environment art & photorealistic world building<br>• Procedural Content Generation (`PCG`, `HiGen`, corridor weighting)<br>• Terrain, landscape materials, masks & lighting/water<br>• Story architecture (`BP_Story*`, `BP_PrologueDirector`, `DT_StoryChapters`, level progression structure)<br>• Cross-system level integration (`Lvl_Prologue_Terrain_Test` → final `Lvl_Prologue`)<br>• Rendering, draw-call, RT, memory & VRAM optimization<br>• Git checkpoints, `.gitignore` hygiene, Git LFS & backup verification | • `Content/AFTERFIST/Environment/**`<br>• `Content/AFTERFIST/Levels/Lvl_Prologue_Terrain_Test.umap`<br>• `Content/AFTERFIST/Levels/Lvl_Prologue.umap`<br>• `Content/AFTERFIST/Story/**` *(architecture & integration)*<br>• `Documentation/**`<br>• Root `.gitignore`, `.gitattributes`, Git commits/pushes |
| **AURA AI** | • Playable character (`Aaranya` / `BP_CombatCharacter`) & locomotion<br>• Skeletons, Control Rig, FullBodyIK, retargeting & animations<br>• Combat mechanics, Echo Combat (`BP_CombatEcho`), hit reactions, stamina/health balance & `WBP_CombatHUD`<br>• Enemy AI (`BP_CombatEnemy`, `BP_CombatAIController`, StateTrees, spawners)<br>• Wildlife (e.g., `P3` Injured Bird actor/AI, ambient forest fauna)<br>• Core gameplay feel, input bindings & combat regression testing | • `Content/Variant_Combat/**`<br>• `Content/Characters/**`<br>• `Content/Input/**`<br>• Dedicated wildlife / enemy / combat Blueprints & Animation assets |

---

## 2. Strict Single-Agent Unreal Editor Lock

Unreal Engine `.uasset` and `.umap` files are binary packages held in memory by a single Editor process. Concurrent MCP calls, asset saves, or PIE runs from two agents will corrupt packages, race viewport focus, or trigger editor crashes.

### Mandatory Lock Protocol
1. **No Concurrent Editor Access:** Never allow Codex and AURA AI to send Unreal MCP commands, edit `Content/`/`Config/`, or start/stop PIE simultaneously.
2. **Explicit User Handover Gate:** Only the user may transfer active Unreal Editor control from one agent to the other.
3. **Pre-Session Preflight (Incoming Agent Must Verify Before Editing):**
   - Confirm the other agent has explicitly reported editor release.
   - Verify `IsPIERunning == false`.
   - Inspect dirty packages (`dirty_maps`, `dirty_content`) and `git status --short`.
   - If unexplained dirty assets or an unexpected PIE session appear, **STOP immediately** and report the conflict to the user.
4. **Release Checklist (Outgoing Agent Must Complete Before Handing Off):**
   - Compile all modified Blueprints/Materials with **0 errors**.
   - Save all modified content and maps (`dirty_maps == []`, `dirty_content == []`).
   - Stop PIE and confirm `IsPIERunning == false`.
   - Terminate all background tasks, timers, and viewport recordings.
   - Report the exact list of created/modified files and explicitly state: **"Unreal Editor control released."**

---

## 3. Shared-Boundary & Integration Rules

- **Gameplay-in-Environment Testing (e.g., `Lvl_Prologue_Terrain_Test`):**
  - **Codex** uses `BP_CombatCharacter`, `BP_CombatGameMode`, and `WBP_CombatHUD` **read-only** via level GameMode override during environment & traversal validation — never editing combat Blueprints or HUD.
  - **AURA AI** tests character, combat, enemy AI, and wildlife in `Lvl_Combat` or a dedicated gameplay test map first, and requests **Codex** (or explicit user approval during an exclusive window) to integrate finalized gameplay actors into `Lvl_Prologue_Terrain_Test` / `Lvl_Prologue`.
- **Story & Wildlife Handoff (e.g., `P3` Injured Bird & `P5` Golden Seed Awakening):**
  - **AURA AI** builds and animates the playable character, wildlife, and enemy AI actors.
  - **Codex** wires story triggers, `BP_PrologueDirector`, `DT_StoryChapters`, checkpoints, and environmental staging without altering combat balance or HUD ownership.
- **Git & Backup Authority:**
  - **Codex** owns curated Git commits, Git LFS verification, `.gitignore` enforcement (strictly keeping all 11 Fab vendor packs out of public GitHub), and milestone backup audits.
  - **AURA AI** must **not** perform Git commits, rebases, force-pushes, or `git reset --hard`.

---

## 4. Prohibited Operations (Both Agents)

- Never use `BlueprintDslToolset.Write`.
- Never perform broad UObject enumeration across the engine.
- Never upload any of the 11 excluded Fab third-party vendor folders to GitHub.
- Never alter global rendering settings, global startup maps, or global GameMode without explicit user authorization.
- Never modify `Documentation/Terrain/Prologue/ANKURA_Prologue_Heightmap_16bit.png`, the 5 terrain masks, or the 7 canonical POI coordinates without explicit user approval.
- Never enable experimental plugins (`Procedural Vegetation Editor`, `Nanite Foliage`) or purchase paid Fab assets.
