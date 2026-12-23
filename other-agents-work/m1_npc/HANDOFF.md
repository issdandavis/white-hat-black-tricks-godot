# Handoff: Milestone 1 NPC routines + living-town check (Codet → Gamer Grok)

Aligned to \`../MILESTONE1_ROADMAP_GATE.md\` (items 15 and 18) and \`studio/MASTER_ROADMAP_DEC18.md\` §4.2.
\`godot_slice/\` was only read; nothing in it was changed. No git writes.

## Files
| File | Install to | What it is |
|---|---|---|
| \`milestone1_town_schedules.json\` | \`res://data/skatepark/\` | 4 districts, 20 route nodes, 19 edges, 4 slots, 13 NPCs, lane/yield tuning |
| \`milestone1_npc_schedule_bridge.gd\` | \`res://scripts/skatepark/\` | \`Milestone1NpcScheduleBridge\`: loads the JSON, resolves every NPC at (slot, sim_time_s, vehicles) |
| \`m1_living_town_check.gd\` | \`res://tools/\` | headless cross-system check (see \`MILESTONE1_CHECK_SPEC.md\`) |
| \`MILESTONE1_CHECK_SPEC.md\` | — | every assertion, threshold, output format |

Source of truth (Python, tested): \`/workspace/shared-tools/skatepark_npcs/skatepark_npcs/town_schedules.py\` + \`data/milestone1_town_schedules.json\` + \`tests/test_milestone1_town_schedules.py\`.

## Schedules
- **Slots (Peyton's 4 canonical):** \`morning_pre_class\` (~07:30, phase morning, clock 07:00–09:00), \`midday_class_bell_rush\` (~12:00, midday, 09:00–14:30), \`afternoon_cafe_row_hangout\` (~15:30–17:30, golden_hour, 14:30–18:30), \`dusk_string_lights\` (~19:00, dusk, 18:30–24:00). Director phases \`morning/midday/golden_hour/dusk\` are accepted as aliases; \`slot_for_minute(clock_minute)\` maps the town clock. (The original brief listed 5 blocks; the gate doc's 4 replaced them.)
- **Cast:** the 8 skaters (marisol, theo_k, priya, gus, june, dev, lena, nico) + 5 locals: mara_barista, ada_commuter, ben_commuter, vic_shopkeeper, rio_busker.
- **Districts:** \`harbor_skatepark\` (live name "Cafe Row Skatepark", door x 40), \`front_st_corridor\`, \`cafe_row\`, \`campus_classes\` (west end of Front St, the class commute point).
- **Crowd per slot (end of slot):** morning park 5 · midday Front St/Cafe Row 8 · afternoon Cafe Row 11 · dusk park 9. So the busy spot moves with the slot, which is the §4.2 "done when".
- **Lanes & traffic:** south sidewalk z -1.5, north z 10.5, carriageway z 0–9, Cafe Row mid-block crosswalk x -0.5, Front St one-way eastbound. NPCs only leave the sidewalk on the crosswalk and hold at the kerb (\`crosswalk_wait\`) while a vehicle's bumper gap is < \`min_vehicle_gap_m\` = 14 m and it is approaching; they resume once it has passed. Vehicles are \`[{id, x, z, vx, half_len}]\`; \`vehicles_from_traffic(main.traffic)\` snapshots live cars.
- **Interiors:** door transitions (cafe, pawn, skatepark) are Interiors scene swaps, so the NPC holds at the street door, then appears at the room spawn (\`entering\`/\`inside\`/\`exiting\`); \`interior_occupancy\` lists who is inside.
- **Clips:** every \`animation_clip_id\` is checked against the 9-pack / 146-clip bank.
- **Park reactions:** unchanged. When a skater is settled in the park, \`reaction_delegate == "skatepark"\`; pass trick/bail/ambient events to \`SkateparkNpcDirector\` via \`bridge.delegate_park_reaction(director, event)\`.

## Bridge API
    var bridge := Milestone1NpcScheduleBridge.new()
    add_child(bridge)
    bridge.setup(7)                                   # res://data/skatepark/milestone1_town_schedules.json
    var snap := bridge.resolve("midday_class_bell_rush", 18.0, bridge.vehicles_from_traffic(main.traffic))
    bridge.resolve_for_minute(main.clock.minute, 0.0)
Each NPC entry has: npc_id, name, kind, block, district, zone, activity, state, frame (world / park_local / interior_local), pos [x, z], route_id, route_progress, on_crosswalk, yielding, yield_reason, yield_vehicle, interior, animation_clip_id, reaction_delegate, present.

Positions are schedule targets, not physics bodies: Gamer Grok moves/animates the NPC nodes toward \`pos\` (park-local and interior-local positions are room-local, since those are separately loaded scenes at Interiors.BASE).

## Verification
- Headless Godot 4.7.2 on a \`/tmp\` copy of \`godot_slice\` (Godot was free): \`m1_living_town_check.gd -- --loop --traffic\` → **PASS 34/34**, \`M1_HASH 7a49c5c20abf6470361729a1a5dd62c3\` twice. Godot replay hash equals the Python reference \`ce33d74d73a55034bfc367186846f2eb\`.
- pytest \`skatepark_npcs\`: 50 passed (38 existing + 12 new).

## Notes
- Steering straight from the gate to the cafe door bailed on a wall (\`bail:wall\`, near x 23–24) because the door sits at z -3.3 against the shopfront. The check rides the sidewalk line z -1.5 instead. This matters for the seamless park ↔ street route (gate item 8).
- \`campus_classes\` is a commute point at the west end of Front St, not the College Hill campus itself.
