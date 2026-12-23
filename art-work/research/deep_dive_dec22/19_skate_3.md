# Deep Dive 19 — Skate 3 (2010) & Bully Skateboarding Comparison

**Builds on existing project research:**
- `/workspace/college-hacker-game/docs/research/sims_skate3_zomboid.md`
- `/workspace/college-hacker-game/docs/research/SKATEPARK_MECHANICS_BULLY_THPS_DEC12.md`
- `/workspace/college-hacker-game/docs/research/SKATEPARK_PLAYTEST_BENCHMARK_DEC17.md`
- `/workspace/college-hacker-game/art-work/research/WORLD_ART_SKATE_TRAILS_DEC9.md`

---

## 1. Making Of
- **Studio:** EA Black Box (Vancouver, BC); published by Electronic Arts (2010).
- **Engine:** **RenderWare** (heavily customized by EA Black Box for procedural physics-driven **Flick-It** right-stick board control, ragdoll bails, and seamless open-city plaza streaming in Port Carverton).
- **Design origin:** Producer Scott Blackwood revealed that EA Black Box originally prototyped *Skate*'s **Flick-It** control scheme as a **text-based prototype** before building full 3D animations, proving that mapping real foot motions (scoop, flick, pop) to the right analog stick felt vastly more expressive and grounded than single-button arcade tricks ([Game Developer — Text-Based Prototype](https://www.gamedeveloper.com/game-platforms/ea-s-blackwood-text-based-prototype-perfected-i-skate-i-s-control-scheme); [Polygon — Flick-It System Interview](https://www.polygon.com/skate-flick-it-deran-chung-interview/); [Jay Balmer Interview](https://www.youtube.com/watch?v=VopyIyQD9NU)).

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *Skate 3 (2010) Full Game (4K 60FPS)* — https://www.youtube.com/watch?v=z3a-jw-jHQ4 (**30.0 minutes**, 02:00–32:00, 20 sampled frames) — Contact sheet: `sheets/19_skate_3_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Camera & grounded street feel:** Immediately iconic **low-angle skate-video camera with subtle fisheye vignette** (`08:39`, `14:43`, `16:14`, `23:49`) — keeping the camera close to the asphalt makes even a modest 2-foot ollie over a grass median (`16:14`) or concrete planter (`19:16`) feel exhilarating and physically real!
- **Campus/civic architecture as skateable playground:** Look at `16:14`, `19:16`, `23:49`, and `31:24` — Port Carverton's University District looks uncannily like a real sunlit Pacific Northwest college campus: sweeping concrete plazas, gently sloped walkways, brick/concrete planter ledges, and grass dividers that double naturally as skate lines without looking like a fake neon skatepark.
- **Comparison to *Bully* skateboarding:** *Bully* treats the skateboard as a snappy, forgiving **point-A-to-point-B town cruiser** (quick hop on/off, simple push/jump, zero complex trick stick-combos), whereas *Skate 3* makes **every curb, bank, and stair set a tactile physics toy** with weight, wheel-bite, and expressive footwork.
- **UI:** Clean, unobtrusive bottom-left multiplier + bottom-right trick callout (`19:16`, `23:49`), plus playful hand-held camcorder cutscenes (`25:20`).
- **What works / what doesn't:** Works: low-to-the-ground camera selling speed, believable civic/campus architecture that skates naturally, grounded physics weight. Doesn't work for us: *Skate 3*'s steep right-stick Flick-It learning curve would overwhelm non-skater RPG players if it's mandatory just to get to class.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** EA Black Box's hardest technical problem was making the skater's feet, knees, and board react procedurally to uneven slopes and landings instead of snapping rigidly to canned animations. Their solution was **physics-driven lower-body IK + board-to-foot contact blending**, which gave *Skate 3* its beloved weighty realism — and hilariously rubbery cartoon-funny bails ([Polygon](https://www.polygon.com/skate-flick-it-deran-chung-interview/)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — "Bully ease + Skate 3 feel" for BullySkate:** Keep basic campus cruising as effortless as *Bully* (one button to hop on/off, smooth push/carve/ollie), while borrowing *Skate 3*'s **low chase camera tilt on speed**, **procedural knee-bend landing compression**, and **goofy cartoon-funny stumble bails** when Jules clips a curb.
- **Borrow — Port Carverton's "natural skateable campus" plaza design:** Design Harbor State's quad steps, concrete planters, and gentle downhill sidewalks (`16:14`, `19:16`, `31:24`) with clean bevels and subtle wheel-scuff decals so skating between class and downtown feels awesome organically.
- **Do NOT borrow:** Don't require complex right-stick Flick-It gestures for basic traversal, and don't add heavy fisheye distortion permanently (keep subtle FOV widen on fast downhills only).
