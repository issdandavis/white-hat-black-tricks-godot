# v7 queue status (Gamer Grok, Dec 4, 2026, times are PT)

Backups: `godot_slice_versions/v7-step1-pre-2026-12-04` (before the props), `v7-steps2-4-final-2026-12-04` (steps 1 to 4 done, 8:00 PM). Later steps below have their own backups.

## Step 1: Graphy 2's props and backdrops (done)
- 11 cafe props on Mara's counter and the window table, 19 dorm glbs, `ghost_outline.gdshader`, `data/rig_slots.json`, three mountain layers and rim strips (`PropPass.backdrop`).
- `PropKit.allowed()` is false on web, low quality and `--no-props`: those get plain boxes and keep the old prism mountains. Cafe props have a 30 m visibility range with fade.
- Waiting (not copied): carved bird + Dust_* layer and the Name Log notebooks. They need an inspect view and must not sit near joke props.
- Licenses are in `art_assets_and_licenses.md` and `CREDITS.txt`. The export presets now include `data/*.json` and drop `assets/props/*` and `assets/backdrops/*` from Web.

## Step 2: moving-day unpacking (done)
`scripts/unpacking.gd`. Two boxes (STUFF (fragile), SOMEDAY) in Jules's room. Take out RAM, SSD, rugged case, build plan, tower case, mailers; carry each (it shows in his hands) and place it on the shelf, desk or floor. The plan sheet goes on a pegboard with seven price tags. Planned parts show as gold ghosts in the tower's slots. Six items, the brief wants at least 5. Flags: `unpacked`, `unpacked_ids`, `moved_in`.
**Data note:** `data/dorm_items.json` has the real names, statuses and prices from Issac's own parts list. It ships in the Windows build. Keep it out of anything public.

## Step 3: essay hearing (done)
`scripts/hearing.gd`. Opens 13:00 to 18:00 at the door at (40, 0, -187.4) once the workshops are done. A hidden stage with a Zeus mural, an unnamed dean with a toupee, a holo card and three camera shots. Two claims; the player picks evidence cards (ride the last bus, the closers interview, the sensor drop). Wrong card = laugh and a retry. Zero evidence is gentle and keeps one revision. Win: "bus saved" sting, thunder (tiny), toupee lift. Terminal has an `evidence` command and a revise mode.

## Step 4: close-up cast benchmark (done)
`--bench_close [--no-hero] [--cast=2|6]`: a fixed orbit 3 to 4 m from Jules, Mara and extra Jules/Mara copies, with the town's NPCs hidden. Medium, 1280x720, Vulkan on the box's CPU renderer (so the numbers are slow in absolute terms; only the A/B means something). Two rounds; round 2 ran at box load 4 to 5, round 1 had a spike at load 11 to 13 (hero day 557 ms was that spike).

| Run 2 (load 4 to 5) | old models, day / night ms | 3D cast, day / night ms | draw calls | triangles |
|---|---|---|---|---|
| cast 2 (Jules + Mara) | 166.6 / 179.3 | 231.1 / 193.8 | 1307 to 1353 (+47) | 530k to 660k (+130k, +24%) |
| cast 6 | 153.1 / 158.4 | 273.3 / 222.3 | 1376 to 1479 (+103) | 542k to 794k (+252k, +46%) |

Round 1 agrees in direction (cast 2 day 154.7 vs 557 spike, cast 6 day 183.6 vs 428.9). So a close-up 3D cast costs about +40% frame time for two people and +78% for six on this renderer (day), less at night (+8% and +40%). The extra people past two cost about 30k triangles each (the farther ones use the LOD twin). On a real GPU the same triangle counts are small; the CPU renderer overstates it. Medium keeps the 3D cast; low and web fall back to the old models.

**Correction to the v6 report:** the v6 A/B bench said "town didn't get slower" and that the path barely framed the cast. The real reason is that `HeroModel.allowed()` returned true as soon as it saw `--quality=medium`, before it reached `--no-hero`, so both v6 runs used the 3D cast. Fixed (the flag now wins); the numbers above are the first valid A/B.

## Screenshots and clip
`screenshots-town/134` to `137` before, `138` to `148` after (cafe counter, mountains noon and golden, bedroom boxes, holding with the gold outline, shelf, done corner, ghost tower with tags, hearing wide, dean thunder, holo card). Clip: `renders/unpacking_and_hearing_v7.mp4` (43 s, 1280x720).

## Follow-ups from Graphy 2's README section 8 (8:23 PM PT message)
Each step below gets a backup and a line here.
