# Purchase props in Jules's basement room — design spec

Status: draft for Gamer Grok (engine owner) and Issac. Design only — no code has been added to the project.
Data source: `/workspace/dorm-sim-assets/items.json` + `images/` (made by Buy Bot, 13 items).
Engine checked: `godot_slice/project.godot` says **Godot 4.7, Forward Plus** (`config/features=PackedStringArray("4.7", "Forward Plus")`).

> **Change note (Dec 5, 2026):** Room sizes and the rig-corner placement now follow the current 13.5 × 10.5 m Section 06 plan (`Chapters/01_Arrival/06_Gym_Basement_Dorm.md`, diagram `docs/research/look_refs/frat_basement_plan_v2.svg`). The props used to sit in the former chapter room, which was 9.0 × 6.0 m on the old 22 × 16 m plan. That room is now 4.0 × 4.0 m and is the clubhouse (and the coal-chute drop), so the rig goes in the dedicated **Rig corner / storage** zone (5.5 × 2.5 m at (4.0, 0.0)). The sleeping-alcove backup is now the bedroom, 4.0 × 2.5 m. The item list and how props show are unchanged.

## The idea in one line
Things Issac really buys show up in Jules's basement room. When Issac upgrades his real PC, Jules upgrades his in-game rig, so the room fills up the same way his real setup does.

## Where it lives
The basement is the basement dorm under the frat house (`Chapters/01_Arrival/06_Gym_Basement_Dorm.md`), now the **13.5 × 10.5 m** frat-house plan (diagram: `docs/research/look_refs/frat_basement_plan_v2.svg`). The props go in the **"rig corner"** in the dedicated Rig corner / storage zone (**5.5 × 2.5 m**, origin (4.0, 0.0) on the south wall). That is its own room on the Section 06 plan, not the former chapter room. The chapter room is now **4.0 × 4.0 m** at (9.5, 6.5); it is cleaned up to become the clubhouse, and it is also the coal-chute drop, so it is the wrong place for the desk and the ghost PC. If the rig-storage room is too tight, use the sleeping alcove / bedroom (**4.0 × 2.5 m** at (0.0, 0.0)) as a backup spot. Either way it opens with the cleanup tasks after Section 11.

## Prop slots
| Slot | What it is in the room | Holds |
|---|---|---|
| `desk` | A salvaged folding table with Jules's current laptop/PC (the "HP Pavilion" stand-in) | Small owned parts, tools, the current machine |
| `pc_case` | The inside of the open PC on the desk/floor, with named sub-slots: `ram_1`, `ram_2`, `m2_1`, `m2_2`, `gpu`, `cpu`, `board`, `psu` | Parts that go *inside* a machine |
| `shelf` | Wall shelf above the desk | External drives, cases, boxed stuff |
| `wall` | Pegboard / corkboard | Build plan sheet, receipts, price tags for planned parts |
| `floor` | Floor next to the desk | Big items (PC tower) and shipping boxes for ordered items |
| `toolbox` | Small tool tray on the desk | Repair tools |

Two machines share the `pc_case` idea:
- **Current machine (`for_machine: hp_pavilion`)** — sits on the desk, side open, shows `ram_1` and `m2_1`.
- **Future build (`for_machine: gpu_build`)** — the Fractal North XL tower on the floor. Until it's bought it's an empty glowing outline, and its insides are outlines too.

## Item → slot table (all 13 items)
| id | status | image? | slot | how it shows |
|---|---|---|---|---|
| crucial-ddr4-16gb | owned | yes | desk → `pc_case/ram_1` (hp_pavilion) | Full prop. Note says "waiting for a friend to install," so first it lies on the desk; after the in-game install task it moves into `ram_1`. |
| kingston-nv3-2tb | ordered | yes | floor box → later `pc_case/m2_1` (hp_pavilion) | Shipping box on floor until owned, then installs into `m2_1`. |
| sandisk-portable-ssd-2tb | owned | yes | `shelf` | Full prop. |
| ruggard-case | owned | **no** | `shelf` (next to the SanDisk) | Placeholder card (see below). |
| ifixit-essential-toolkit | ordered | yes | floor box → later `toolbox` | Shares one box with the strap (same order M00IL8P50). |
| ifixit-antistatic-strap | ordered | yes | floor box → later `toolbox` | Same box as toolkit. |
| case-fractal-north-xl | planned | no | `floor` (gpu_build tower) | Glowing outline + tag $194.99. |
| mobo-asus-proart-x870e | planned | no | `pc_case/board` (gpu_build) | Outline + $511.99. |
| cpu-ryzen9-9950x | planned | no | `pc_case/cpu` (gpu_build) | Outline + $539.00. |
| ram-klevv-64gb-ddr5 | planned | no | `pc_case/ram_1`+`ram_2` (gpu_build, it's a 2-stick kit) | Outline + $1,079.99. |
| ssd-samsung-990pro-2tb | planned | no | `pc_case/m2_1` (gpu_build) | Outline + $408.95. |
| gpu-msi-rtx5080 | planned | no | `pc_case/gpu` (gpu_build) | Outline + $1,652.66. |
| psu-corsair-rm1000x-shift | planned | no | `pc_case/psu` (gpu_build) | Outline + $169.99. |

Wall: a "build plan" sheet on the pegboard lists the 7 planned parts and the running total (**$4,557.57** from the listed prices — planned, not paid). The Kingston NV3 note says it can move to the future build later; `m2_2` on the gpu_build is kept free for that.

How the table was made: use `prop_hint` from the JSON first, then the sub-slot comes from `category` + `name` (RAM → ram slot, M.2/NVMe → m2, etc.) and `for_machine` decides which machine. A small override table in the game (id → slot) beats the automatic guess, so odd items can be fixed by hand.

## How statuses show
- **owned** → the full 3D prop or an image card on a stand, in its slot. Lit normally.
- **ordered** → a cardboard shipping box on the `floor`, with a label showing store and short order number (e.g. "iFixit · M00IL8P50"). Items with the same `order_number` share one box. Interacting with it says "Arriving soon." When the JSON changes to owned, the next load shows the "unbox" moment and the item moves to its real slot.
- **planned** → an empty **glowing outline** in the slot with a hanging price tag (`price_usd`, labeled "planned"). Use the look guide's accents: gold `#FFCC40` outline, coral `#FF3D6B` tag. Soft pulse, not flashing. This is how the whole GPU build looks at first — a ghost PC waiting to be filled.
- Unknown status → treat as planned and log a warning.

## Missing images → placeholder card
If `image` is null or the file isn't found:
- Show a flat card (like a trading card / index card) in the slot: item name, brand, and a simple icon by category (drive, chip, tool, box, case).
- Muted paper color with a thin coral edge so it still fits the room.
- Planned items without images just use the outline; the card only appears when someone looks closely or in the inventory list.
- Never block loading because of a missing picture.

## How the game loads the data
- At startup (or when the basement scene loads), read `items.json` from a **configurable path**. Default: `user://dorm_items/items.json`, with a project setting or command-line override pointing at `/workspace/dorm-sim-assets/items.json` during development. Image paths in the JSON are relative to the JSON file's folder.
- Load PNGs at runtime as images → textures (they're not imported assets, so this works with a folder outside the project).
- If the file is missing or broken: room still loads, slots stay empty, log one warning.
- Optional: a "refresh" button on the in-game terminal re-reads the file, so new real purchases show up without restarting.

Suggested shape (pseudocode only — not in the project):
```
class PurchaseItem (Resource):
    id, name, category, brand, model : String
    price_usd : float or null
    status : "owned" | "ordered" | "planned"
    image_path : String or empty
    prop_hint : String          # desk / shelf / floor / pc_case ...
    for_machine : String        # hp_pavilion / gpu_build
    order_number : String or empty
    note : String
    texture : Texture2D (filled at load, may be null)

class PurchaseCatalog:
    load(json_path) -> list of PurchaseItem
    slot_for(item) -> slot name   # override table first, then prop_hint + category rules

class RigCorner (Node3D in the basement):
    has Marker3D children named like the slots (desk, shelf, floor, toolbox, wall,
      hp_pavilion/ram_1, hp_pavilion/m2_1, gpu_build/gpu, ...)
    on ready: catalog.load(path); for each item: spawn prop / box / outline at its marker
```

## Tie-in to cleanup and the hacker theme
- **Cleanup first:** the rig corner is one more cleanup task: "Set up a workstation" — clear the table, power the outlet (needs the breaker task), hang the shelf. Until then, owned items sit in a pile and boxes stack by the door.
- **Real upgrades = game upgrades:** installing the Crucial RAM in-game (needs the iFixit strap once it's owned — a nice "no static!" moment) gives Jules's terminal a small boost, e.g. more open tools at once. The NV3 adds storage for scripts/loot. Each real part = a small, honest perk, never pay-to-win.
- **Ghost build as a goal:** the glowing GPU build is a long-term goal on the wall. Filling parts unlocks bigger hacker jobs (e.g. GPU = faster password-cracking minigame). Price tags make it feel like a real savings goal.
- **Frat hook:** a working rig corner, next to the cleaned chapter room, helps the basement feel like a clubhouse, helping recruit members (Amari, Holland, Ski).
- Keep it fun and readable: prices shown only on planned tags and the wall sheet, not shoved in your face.

## First-step build list for Gamer Grok
1. Greybox a rig corner in the basement scene: table, shelf, pegboard, floor spot, tool tray, with named Marker3D slots (including the sub-slots for both machines).
2. Write the loader (catalog + slot rules + override table) reading the configurable path; test against `/workspace/dorm-sim-assets/items.json`.
3. Three display types: image card/prop (owned), shipping box (ordered, grouped by order number), glowing outline + price tag (planned).
4. Placeholder card for missing images (the Ruggard case is the test case).
5. Hook one interaction: install the Crucial RAM into `ram_1` and show a tiny terminal perk.
6. Later: wire it into the cleanup checklist and add the terminal "refresh" command.

Don't edit the asset folder from the game; it's read-only input owned by Buy Bot.
