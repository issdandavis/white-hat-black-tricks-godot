# Gadgets status: Hi-Fi Workbench, Book Scanner, Chemistry Set & PC Desk (Dec 17, 2026)

Issac asked to raise the visual fidelity of the dorm gadget workbench, Book Scanner, and PC desk, and to add a Bully-style chemistry set as a second unlockable gadget.

## Files
- `data/gadgets.json`: gadget registry with `book_scanner` (6 parts, $20, 3 books) and `chem_set` (4 lab parts, $14, 3 recipes).
- `scripts/gadgets/bench_meshes.gd`: procedural high-fidelity chemistry/maker workbench (CC0 Poly Haven wood PBR via `PbrLib`, 3 drawers with brass cup pulls, perforated pegboard with hanging tools & coiled tubing, articulated arm lamp, transparent rough-glass distillation/titration glassware with tinted liquids, test tube rack, mortar & pestle, labeled reagent bottles, wash bottle, dropper, goggles, open notebook) and upgraded Book Scanner (aluminum extrusion frame, 6-blade blower fan, silicone wheel, dual servos with horns, camera on mast, glowing LED strips, cables, printed book pages).
- `scripts/gadgets/pc_desk_upgrade.gd`: upgraded Jules's PC desk (wired in `scripts/world_builder.gd`) with curved ultrawide CampusOS monitor, monitor light bar, per-key RGB mechanical keyboard, gaming mouse with glowing logo, game controller, dark desk mat, wood desk, and teal LED back strip.
- `scripts/gadgets/gadgets.gd`: unlock/build/minigame state (`GameState.flags.gadgets`), Book Scanner page-flipping minigame, Chemistry Set timing minigame, and CampusOS `scans` / `brews` output.
- `scripts/terminal.gd`: added `brews` / `brew` command alongside `scans` / `scan`.
- Checks: `tools/gadgets_check.gd`. Stills: `tools/gadgets_stills.gd`.

## Chemistry Set flow & controls
1. Stand at the south end of the workbench (`p.z > BENCH.z + 0.16`) and press **[E]** (gamepad X / touch Interact) to buy the 4 lab parts ($14 total): borosilicate glassware kit ($4), brass Bunsen burner & stand ($4), Liebig glass condenser ($3), starter reagent bottles ($3).
2. With all 4 parts, press **[E]** to set up the Chemistry Set (lights the Bunsen burner, grants `build` XP: Handiness +2, Creativity +2).
3. Press **[E]** to brew the next recipe: *Harbor Focus Tea* (4 steps, `study` XP), *Prank Smoke Pellet* (5 steps, `workshop` XP), or *Low-Tide Stink Vial* (5 steps, `workshop` XP).
4. **Timing minigame:** a marker sweeps across the bar; tap **[E]** inside the green sweet spot to advance each step (missing causes a brief fizzle and lets you retry). Pause closes early.
5. **CampusOS:** type `brews` to list brewed items; `scans` / `scan N` still lists and opens scanned books.

## Checks (Dec 17, 2026)
- `tools/gadgets_check.gd`: **PASS 43/43** (run twice, deterministic)
  - `GADGET_HASH`: `62b51c30b86f730bdccd389618022d58`
  - `CHEM_HASH`: `be2ebafbf7bcc94f402d8500faf82d3c`
- `tools/loop_check.gd -- --loop` (solo): **PASS 71/71**, `LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe`
- `tools/skills_activity_check.gd`: **PASS 15/15**

## Stills (Forward+ / Vulkan)
- PNGs (`renders/gadgets/`): `01_bench_wide.png`, `02_glassware_closeup.png`, `03_scanner_closeup.png`, `04_pc_desk.png`, `05_chem_mid_brew.png`
- JPEGs (`/workspace/loop_share/`): `gadgets_hifi_01_bench_wide.jpg`, `gadgets_hifi_02_glassware_closeup.jpg`, `gadgets_hifi_03_scanner_closeup.jpg`, `gadgets_hifi_04_pc_desk.jpg`, `gadgets_hifi_05_chem_mid_brew.jpg`

## Still placeholder
- Chemistry brews are recorded in save state and CampusOS `brews`, but are not yet throwable/consumable inventory items in town.
- Book Scanner OCR is still simulated from `data/gadgets.json` (no local OCR/MCP server), and `scan N <chapter>` / `help` entries are not wired yet.
- No gadget-specific touch buttons (uses standard Interact).
