# v9 status: shooting feel + KCD-style outskirts (Dec 5, 2026, PT)

Request (Issac, 1:35 AM PT): research CoD: Mobile-style shooting and Kingdom Come: Deliverance outdoors, then build the top borrows.

## Step 0: research: DONE (about 1:40 AM PT)
- `docs/research/shooting_and_outdoor_research.md`: summary, verified/unverified tables, a ranked borrow list, implementation notes, MLA Works Cited.
- Backup before code: `godot_slice_versions/v9-step1-pre-2026-12-05`.

## Step 1: shooting feel + Skyforge Drone Range: DONE (about 1:48 AM PT)
- scripts/dive.gd: ADS (right mouse or Q), light tier-scaled aim assist (slowdown + gentle pull only while you aim), recoil kick with recovery, hit markers, score pops, streak multiplier, grades.
- New CADET world "Skyforge Drone Range": 75 s, 3 waves (drones, then shield knights). Rig menu option 4.
- Smoke checks added (_smoke_v9). The first checks run failed two timing-based checks under load (ADS zoom, recoil recovery); both now wait on real time instead of frame counts.
- Screenshots 205-210 in screenshots-town/.

## Step 2: Cedar Ridge Outskirts: CODE DONE, smoke OK (about 1:53 AM PT)
- scripts/outskirts.gd (new): countryside east of town (x 190-470), dirt road loop with 6 signposts, windmill knoll, pond, Hermes' Waystone, cairn, lookout, fields, instanced forest (chunked, F2 quality scaled), deer that bolt, bird flock, 3 travellers on a fixed loop (never follow Jules), fireflies and morning mist, lanterns at night.
- Hill trail from College Hill (east edge) down to the outskirts.
- Backup: godot_slice_versions/v9-step2-outskirts-2026-12-05 (includes step 1).
- Next: outdoor screenshots, clip, benchmark, exports.
