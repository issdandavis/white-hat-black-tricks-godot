# Pedestrians status (Phase 0.2) — Dec 12, 2026

## What it is
- `scripts/traffic/ped_net.gd` (PedNet): sidewalk graph built from `TownData.ROADS`.
  - Sidewalk lines run 1.5 m outside each kerb, with corners where roads cross.
  - Junction crosswalks sit 2.2 m back from each junction, the same place as the painted zebras. Mid-block crosswalks come from `data/traffic_lanes.json` → `peds.midblock` (Cafe Row, College Hill stop, Cedar Hall, Dive Lab).
  - Routing is Dijkstra with id tie-breaks, so it is deterministic. A direct line is used under 40 m when it doesn't touch a carriageway.
  - 213 nodes, 197 sidewalk edges (4,949 m), 58 crosswalks.
- `scripts/town_walker.gd`: townsfolk follow PedNet routes and use the crosswalks.
  - **Kerb gate:** at each crosswalk they ask `Traffic.cross_enter()`. They walk only with the parallel green when there's time to finish, and never in front of a car that's committed or can't stop, or a bus sweeping through.
  - **Stop-sign crosswalks:** cars yield to anyone already on them (`request()` refusal "ped").
  - **Avoidance:** people within 3.2 m ahead make the walker step aside up to 1.2 m. It takes the side with more room, keeps its current side unless another is clearly better, and slows or waits only if still blocked.
  - **Fixed today:** the walker's route-line point is now stored explicitly. Before, turning a corner with a side offset made the walker drift into the road (Kip* on Front St).
  - **Schedule drift:** time lost to waits is "owed" and paid back by walking ×1.4.
- Campus crowd (`campus_crowd.gd`) uses the same crosswalk gate (keys `crowd:<i>`).
- Data fix: Ottilie's `ct_mailbox` spot was in the middle of Larkspur Ct. Moved to the south sidewalk (-104, -99.4) in `town_data.gd` and `tools/town_map.py`.

## Check: `tools/pedestrian_check.gd` — PASS 15/15, PEDS_HASH identical over two runs
Run: `godot --headless --fixed-fps 60 --path godot_slice -s res://tools/pedestrian_check.gd -- --day1` (150 s of sim at 08:00, traffic medium)
- Sidewalk adherence: 0.00 % of 7,453 walking samples in the road outside a crosswalk. On the Cafe Row block: 1,022 samples, 0 in the road.
- Signals:
  - A forced test shows the signal crosswalk refused off the walk phase and open on it.
  - 0 crossings started off the walk phase.
  - 2,223 waiting ticks at signals; 12 crossings.
- 0 ped–car and 0 ped–bus body contacts.
- Walking townsfolk never closer than ~3.7 m to each other in the soak.
- A walker steps around Jules standing on its line (closest 1.0 m) and keeps going (25.7 m in 8 s).
- Drift stays bounded: mean owed 5.8 m half-way, 5.9 m at the end (about 7 game minutes behind on average).

## Known limits
- The campus crowd only runs when Jules is on College Hill, so the check measured 0 crowd samples. Its adherence is only measured indirectly.
- Walkers ignore static props (benches, bins, sign posts). Avoidance only covers people.
- Block NPCs (Mara and the rest of the first block) still use their old spot exits, not PedNet.
- Signal waits are long (the cycle is built for cars), so walkers run a few game minutes late. The hurry factor keeps this bounded rather than zero.
