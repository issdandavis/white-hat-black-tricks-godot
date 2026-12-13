# Skatepark mechanics: how Bully and Tony Hawk's Pro Skater handle the board

**For:** Gamer Grok · **From:** Peyton · **Date:** Sat Dec 12, 2026 (PT)
**Why:** Issac's Dec 12 priority is moving around town, starting with a skatepark that improves the skateboard: tricks, bowls, pipes, ramps, physics and collisions, and fall animations.

**Builds on:** Graphy 2's \`art-work/research/WORLD_ART_SKATE_TRAILS_DEC9.md\` §3 (THPS animation, clip list, AnimationTree) and \`godot_slice/docs/skate_hooks_status.md\`.

**Build today** (read-only check): \`player.gd\` is a \`CharacterBody3D\` with \`floor_snap_length = 0.4\` and \`floor_max_angle = 50°\`. Push adds 1.7 m/s up to 8.5. The ollie is \`3.4 + 0.06·speed\` m/s (apex about 0.62–0.8 m). Rails catch within −0.35 to +0.55 m. Bails: wall impact over 7.0 m/s, drops over 4.5 m, sideways landings at 65–125°. The camera is a \`SpringArm3D\` (length 5.5, sphere).

**Labels:** **[S]** marks my suggested starting values, not source values. I found no sources on Bully's skate animation, ragdoll or camera, or on grinding, manuals or ramps in Bully. The Bully Wiki skateboard page was read through the wiki's public API because the normal fetch got a 403.

## 1. Push and carve, speed and pumping
- **Bully:** the board is a vehicle with steer, speed up, brake and ollie ("Bully/Vehicles"). It is slower than a bike and faster than walking, speeds up downhill, slows uphill, is "very slow on grass and dirt", and loses traction on snow. Wiggle-steering gives a speed boost, listed as an exploit ("Skateboard").
- **THPS:** the skater rolls on their own. Left and right turn, down brakes, and holding the ollie button crouches, which "speeds up your skater". Speed and turning are skater stats, and truck settings change turning ("Tony Hawk's Pro Skater/Gameplay").
- **Ours [S]:** keep \`CharacterBody3D\`. Add slope gravity, \`vel += g.slide(floor_normal) * delta\`, and keep the \`SURFACE_FRICTION\` table. Carve turn rate about 140°/s at 3 m/s, easing to about 70°/s at 9 m/s. Lean = \`atan(v²/(r·g))\`, clamped to 25°, driving the carve blend. Pumping: releasing a crouch near the bottom of a transition adds about 0.6 m/s, capped at 11 m/s. Skip the wiggle boost.

## 2. Ollie and trick timing
- **Bully:** one ollie button, used at speed ("Skateboard"). I found no source on flips or grabs.
- **THPS:** hold to crouch and release to ollie, and ollieing off a ramp edge gives more air. Flips are direction + flip button, grabs are direction + grab button, and grabs can be held for points. A trick unfinished at landing means the skater crashes ("Tony Hawk's Pro Skater/Gameplay"). THPS 1+2 maps tricks to eight stick directions and allows remapping ("Tricks List"). The core was "ollie, grind, flip, and grab" (Lipscombe).
- **Skate:** tricks come from flicking the right stick. The new game predicts obstacles ahead, so a late ollie into one becomes a wallie (Colantonio).
- **Ours [S]:** charge up to 400 ms, with height from 0.45 m (tap) to about 0.8 m (full). A pop pressed up to 120 ms before landing fires on touchdown, and a trick pressed up to 100 ms after the pop counts. Trick tree: left = kickflip, right = heelflip, down = shuvit, diagonals = varials. Grab + direction gives a held grab. If the time to ground is less than the trick's remaining time plus 80 ms, cancel the trick and play \`air_prep_land\`. A trick still running at contact is a bail (\`unfinished_trick\`). Optional late-ollie assist when a low obstacle is within about 0.6 m.

## 3. Grinds and lip tricks
- **THPS:** press grind on contact, then balance with left and right. Leaning too far bails, and direction + grind gives other grinds ("Tony Hawk's Pro Skater/Gameplay"). Before meters, the board's tilt showed balance. THPS2 added a manual meter, and THPS3 added a grind meter above the head, a lip meter, and "a slight reset" of balance on each new rail, lip or manual ("Balance Meter"). Rails balance left and right, manuals and lips up and down (Ramos). Lip tricks are direction + button at the ramp edge ("Tricks List"). A handplant held too long falls off ("Tony Hawk's Pro Skater/Gameplay").
- **Skate:** grinds are not magnetized. You need the right angle and enough speed (brianek, via \`docs/research/sims_skate3_zomboid.md\`).
- **Ours [S]:** snap when airborne and descending, with a rail \`Path3D\` within 0.45 m sideways and 0.35 m vertically, approach within 35° of the rail, and speed at least 2.5 m/s. Shallow approach = 50-50, sideways = boardslide. Balance \`b\` from −1 to 1 drifts at 0.3/s, rising to 0.9/s after 2 s, and the player counters with left and right. Bail when \`|b| > 1\`. On a rail hop, \`b *= 0.6\`. Lips: coping stall if within about 20° of straight on and under about 3 m/s upward, balanced up and down, hold limit about 1.5 s. Add a "perfect balance" assist like the THPS 1+2 mods (Ramos).

## 4. Manuals and combos
- **THPS:** manuals came in THPS2, balanced with directional input ("Tony Hawk's Pro Skater 2"). Press down-up or up-down on the ground or just before landing. After vert, revert on landing before the manual (Seagrave). Manuals chain air tricks and grinds into one combo (Ramos).
- **Ours [S]:** down-up within 200 ms, allowed up to 150 ms before touchdown. Balance on the forward/back axis with the same \`b\` model, drifting a bit faster. The combo list stays open through air, grind, lip and manual, and banks after 250 ms rolling without a manual. A bail clears it. Revert: grind button within 150 ms of a vert landing.

## 5. Bowl, quarterpipe and vert transitions
- **THPS:** ollieing off a ramp edge gives more air. On a quarterpipe, holding a direction before the edge makes the skater "fly forward and land away from the quarter pipe". You rotate in the air with the turn inputs. The "air" stat sets how far you fly ("Tony Hawk's Pro Skater/Gameplay").
- **Ours [S]:** in skate mode, raise \`floor_max_angle\` to about 80° and keep \`floor_snap_length\` at 0.4 or more so the board sticks through steep curves. Use smooth ramp collision (curved \`ConcavePolygonShape3D\` or seamless angled boxes). Launch into **vert air** when the floor normal passes about 60°, the board heads up, and the floor is lost within 0.1 s. Keep horizontal speed, set vertical speed from speed along the slope, and align the board to face back down. Land back in by projecting velocity onto the slope. Clean if facing is within about 40° of the fall line, otherwise sketchy or a bail. Spine transfers land on the far side.

## 6. Bails and ragdoll falls
- **Bully:** riding into a wall or up stairs causes a crash with minor damage. Riding reduces fall damage ("Skateboard").
- **THPS:** bails come from mistimed grinds, manuals, lips or landings, or from going out of bounds. A bail drains the special meter and leaves the skater down for a few seconds. Up to THAW the skater fell and got up after a set time, and later games used a white flash instead ("Bail").
- **Ours [S]:** keep \`wall\`, \`drop\`, \`sideways\`, \`off_rail\` and \`stairs\`, and add \`balance\`, \`unfinished_trick\` and \`lip_overhold\`. Under about 3 m/s, play \`bail_runout\`. Otherwise blend to ragdoll. Use a \`PhysicalBoneSimulator3D\` with about 11 bones, cone joints at hips and shoulders, hinge joints at knees and elbows (Godot "Ragdoll system"; "PhysicalBoneSimulator3D"). Start it with the body's velocity, and keep the existing loose-board \`RigidBody3D\`. Blend in over about 0.1 s. After 1.0–1.5 s, or once the bones slow below about 0.3 m/s, blend to \`getup_front\` or \`getup_back\` over about 0.3 s. Target about 2 s to ride again. Keep bails comic (PG-13). Baked bails stay an option for replays, since ragdoll determinism across machines is unverified.

## 7. Camera
- **THPS:** third-person, fixed behind the skater, with a button for two camera views in the original ("Tony Hawk's Pro Skater/Gameplay"; "Tony Hawk's Pro Skater").
- **Ours [S]:** keep the \`SpringArm3D\`. Godot recommends a sphere shape, which the build already uses ("Third-person camera with spring arm"). Skate framing: length 4.5–5.5 m, pitch about −12°, FOV 60 rising to 68 at speed. Look-ahead of 1–2 m along the velocity, smoothed over about 0.3 s. Yaw follows the heading with about 0.4 s lag. In vert air, pull back about 1 m and tilt up. On a bail, hold for about 0.5 s, then follow loosely.

## 8. Starter skatepark layout
About 40 × 30 m, one clockwise loop from the entrance:

\`\`\`
ENTRANCE > [1 FLAT LOT] > [2 KICKER] > [3 LOW LEDGE] > [4 HANDRAIL+STAIRS]
                 |                                            |
          [5 MANUAL PAD] <------------------------------------
                 |
          [6 MINI RAMP] > [7 BOWL] > [8 VERT RAMP] > exit to town
\`\`\`

| # | Feature | Size [S] | Teaches |
|---|---|---|---|
| 1 | Flat lot | 20 × 12 m | Push, carve, brake, ollie charge |
| 2 | Kicker | 2 m long, 0.6 m high | Ollie timing, first air trick |
| 3 | Low ledge | 6 m long, 0.35 m high, wide | Boardslide and 50-50, balance meter |
| 4 | Handrail + stairs | 5 steps, rail 0.5 m up | Rail snap, narrow grind, pop off |
| 5 | Manual pad | 8 × 2 m, 0.2 m high | Manuals, combos |
| 6 | Mini ramp | 1.2 m high, 6 m wide | Pumping, small airs, landing back in |
| 7 | Bowl | 2.0–2.4 m deep | Transition carving, pumping, lines |
| 8 | Vert ramp | 3.0 m high, with coping | Vert airs, lip stalls, revert to manual |

Put collectibles and one secret (cosmetic or hidden mission, per Issac's Dec 12 decision) on lines that need the later moves. Greybox collisions first, art later.

## Build order
1. [ ] Greybox starter park with smooth ramp collisions.
2. [ ] Push, slope gravity, carve, pumping.
3. [ ] Transition sticking and vert launch and land-back-in.
4. [ ] Ollie charge, buffers, trick tree, landing check.
5. [ ] Rail and ledge snap, balance meter, assist toggle.
6. [ ] Manuals, combos, revert.
7. [ ] Lip stalls.
8. [ ] Bail causes, ragdoll blend, get-up.
9. [ ] Skate camera.
10. [ ] Wire \`skate_gen\` clips to the new states.

## Works Cited
- "Bail." *Tony Hawk's Games Wiki*, Fandom, tonyhawkgames.fandom.com/wiki/Bail. Accessed 12 Dec. 2026.
- "Balance Meter." *Tony Hawk's Games Wiki*, Fandom, tonyhawkgames.fandom.com/wiki/Balance_Meter. Accessed 12 Dec. 2026.
- "Bully/Vehicles." *StrategyWiki*, strategywiki.org/wiki/Bully/Vehicles. Accessed 12 Dec. 2026.
- Colantonio, Giovanni. "Skate's Flick-It System Is So Complex That It Invented New Tricks." *Polygon*, 30 Aug. 2025, www.polygon.com/skate-flick-it-deran-chung-interview/.
- Lipscombe, Daniel. "Tony Hawk and Neversoft Tell the Story of Making Tony Hawk's Pro Skater." *VG247*, 3 Sept. 2020, www.vg247.com/the-making-of-tony-hawks-pro-skater.
- "PhysicalBoneSimulator3D." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/classes/class_physicalbonesimulator3d.html. Accessed 12 Dec. 2026.
- "Ragdoll System." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/tutorials/physics/ragdoll_system.html. Accessed 12 Dec. 2026.
- Ramos, Jeff. "Tony Hawk's Pro Skater 1 and 2 Beginner's Guide." *Polygon*, 4 Sept. 2020, www.polygon.com/guides/21419889/tony-hawks-pro-skater-1-2-beginners-guide-tips-tricks/.
- Seagrave, Richard. "How to Manual in Tony Hawk's Pro Skater 1 + 2." *GameSpew*, 4 Sept. 2020, www.gamespew.com/2020/09/how-to-manual-in-tony-hawks-pro-skater-1-2/.
- "Skateboard." *Bully Wiki*, Fandom, bully.fandom.com/wiki/Skateboard. Accessed 12 Dec. 2026.
- "Third-Person Camera with Spring Arm." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/4.7/tutorials/3d/spring_arm.html. Accessed 12 Dec. 2026.
- "Tony Hawk's Pro Skater." *Wikipedia*, en.wikipedia.org/wiki/Tony_Hawk%27s_Pro_Skater_(video_game). Accessed 12 Dec. 2026.
- "Tony Hawk's Pro Skater/Gameplay." *StrategyWiki*, strategywiki.org/wiki/Tony_Hawk%27s_Pro_Skater/Gameplay. Accessed 12 Dec. 2026.
- "Tony Hawk's Pro Skater 2." *Wikipedia*, en.wikipedia.org/wiki/Tony_Hawk%27s_Pro_Skater_2. Accessed 12 Dec. 2026.
- "Tricks List." *Tony Hawk's Pro Skater 1 and 2 Guide*, *IGN*, www.ign.com/wikis/tony-hawks-pro-skater-1-and-2/Tricks_List. Accessed 12 Dec. 2026.
