# Harbor End open world (v3), status as of Fri Dec 4, 2026, ~10:00 AM PT

## Done and checked
1. **Graphics pass, frozen and stable.** Soft shadows, ambient occlusion and bounce light (SSAO/SSIL), glow, filmic tone, depth fog, night window glow and light spill, a low street camera, softer character shading, a HarborNet route-glow view (V), openable fridge/drawers/washers/SNAX/pastry case, walls that cut away when you're inside, and far-off mountains and sea so the town doesn't end in a void.
2. **Bullworth research:** `../docs/research/bullworth_map.md`, used as a layout guide only, with MLA works cited.
3. **Original town map:** `docs/harbor_end_town_map.md` (+ `docs/harbor_end_map.png`, `docs/harbor_end_map_ascii.txt`), generated from `tools/town_map.py`.
4. **Open-world greybox:** six districts, roads, sidewalks, 60 buildings, chunk hiding beyond 300 m, one bus loop with six stops (the 23:45 Cafe Row rule is unchanged), and 10 townsfolk on their own routines.
5. **Skateboarding + light parkour:** push and coast, ollie, grinding rails and ledges, manual, bails with a real flying board, carry and drop, vault, climb and ledge grab.
6. **Checks:** smoke (with town + board tests), run_checks.sh, backend pytest 45/45, ChoiceScript harness PASS (20 seeds x 5 runs). 27 new screenshots are in `../screenshots-town/`, and the tour is `../renders/open_world_tour_v1.mp4`.

## Greybox, not finished
- Buildings are coloured boxes with window tiles. There are no interiors outside Cafe Row.
- Townsfolk are placeholders (names with *) with simple routines and no story beats.
- The bus loop is timetable-driven. There are no traffic cars besides parked ones.
- Skate tricks are a small set: no flips, no score combos, no replays.

## Next steps (suggested order)
1. Playtest skating feel on a real PC (Windows build) and tune push speed, ollie height and grind snapping.
2. Pick 2-3 hero spots (Mill Square, Hill Stairs, Ferry Landing) and give them real models.
3. Give townsfolk one small story beat each, plus Kip's skate challenge.
4. Add bikes, traffic, and unlocking districts story by story (like Bullworth's chapters).
