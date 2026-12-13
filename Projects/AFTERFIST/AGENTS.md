# AFTERFIST Project Rules

## Project Context
- Unreal Engine 5.9 project: `AFTERFIST.uproject`.
- Current validated checkpoint: `489d62c` (Sector 1 environment and hierarchical PCG validation).
- Read `Documentation/AI_HANDOVER.md`, `Documentation/AI_TASK_OWNERSHIP.md`, `Documentation/Terrain/ANKURA_Master_World_Plan.md`, the Prologue terrain instructions, and the `Documentation/Environment/` plans before environment work.
- Preserve the canonical ANKURA story sequence, locations, POI coordinates, heightmap, and five terrain masks.

## Ownership Boundaries
- Codex owns terrain, environment, PCG, story architecture, integration, optimization, and curated Git work.
- AURA AI owns character, animation, combat, enemy AI, wildlife, and gameplay implementation.
- Only one agent may edit through the live Unreal Editor or run PIE at a time. Confirm the editor handoff and PIE state before modifying assets or levels.
- Do not edit AURA-owned gameplay assets or protected combat/story framework assets without explicit coordination and authorization.
- Keep environment work in the dedicated Prologue terrain/test assets until sector validation and final assembly are approved.

## Safety and Asset Rules
- Never use `BlueprintDslToolset.Write`.
- Never alter global project settings, startup maps, or global GameMode without explicit user approval.
- Never modify the canonical heightmap, terrain masks, or POI coordinates without explicit user approval.
- Never stage or upload Fab vendor packs; preserve their exclusions and licenses. Do not reinstall packs that are already present.
- Never reset, revert, overwrite, or stage another agent's uncommitted work. Review `git status` and stage only explicitly intended files.
- Do not close or restart Unreal Editor programmatically. If a restart is required, ask the user to perform it.
- Use the Live Coding toolset for C++ changes; follow the required rebuild handoff if Live Coding cannot apply a change.

## Development Priorities
1. Complete Sector 2 from P4 to P5, preserving the 24 m Golden Seed awakening clearance and playable corridor.
2. Complete Sector 3 from P5 through P6 to P7, including the checkpoint and Forgotten Village threshold.
3. Integrate existing story systems into the playable Prologue and coordinate gameplay integration with AURA.
4. Build the opening myth cinematic from existing assets and systems.
5. Benchmark standalone before increasing environmental complexity; focus vegetation and detail on the playable route.
6. Verify a complete standalone vertical slice, then package a Windows build.
- Target the RTX 5050 Laptop GPU (8 GB VRAM) and roughly 24 GB system RAM. Prefer stable gameplay and acceptable image quality over Epic scalability.

## Handoffs and Verification
- Preserve existing validated combat, story, Sector 1, and PCG work; avoid repeating lengthy audits unless a blocker or changed state requires it.
- Before releasing the editor, stop PIE and save only the work owned and changed in that session. Report exact modified assets/files and any remaining dirty state.
- Keep documentation and Git commits narrowly scoped. Confirm secrets are absent and vendor assets are excluded before any public-facing commit or push.
- Backups containing Fab dependencies must follow `Documentation/Environment/ANKURA_Local_Backup_Plan.md`; do not create or upload one without appropriate user authorization and a suitable destination.
