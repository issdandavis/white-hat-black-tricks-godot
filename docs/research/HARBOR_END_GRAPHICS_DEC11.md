# Harbor End visual review

Two reviewers looked at the existing town scenes, lighting and NPC schedules. These are directions for a later art pass. The current gameplay changes add visible keepsakes to Jules’s room and leave the town lighting and street surfaces alone.

## Harbor End streets and lighting

*Review of build 0419a74. The following changes are proposals.*

The [daytime Cafe Row view](https://github.com/issdandavis/white-hat-black-tricks-godot/blob/0419a74242cb5059e87e62f8ac440db84b5057b4/godot_slice/renders/traffic/traffic_cafe_row_day.png) has a strong route through town. The repeating curb seams and nearly spotless edges make the street feel new. At [dusk on Front Street](https://github.com/issdandavis/white-hat-black-tricks-godot/blob/0419a74242cb5059e87e62f8ac440db84b5057b4/godot_slice/renders/traffic/traffic_front_st_dusk.png), the nearest pink lamp attracts more attention than the cafe entrance. Keep the warm shop lights and blue mountains.

1. **Give worn surfaces a reason.** In `look_pass.gd`, use the existing wear textures for a patched bus stop, dark runoff below a drain and scuffs beside the laundromat door. Vary them by a stable street seed. Give the grind rail a polished upper edge and a chipped base in `town_art.gd`. Keep the route highlight available on demand in `route_net.gd`.
2. **Make the street readable at skating speed.** In `day_night.gd`, lower the closest lamp’s emissive intensity before changing global exposure. Keep one warm, legible entrance per block. Preserve the current 4/8/16 pooled lights on Low/Medium/High. Test dry dusk separately from rain because asphalt roughness already changes with darkness.
3. **Show the gym’s progress outside.** A worn painted sign identifies the building in daylight. After the lighting repair, warm windows and a parked bike tell Jules practice is on. Reuse the chunked instances in `street_density.gd`. Save before-and-after shots with the existing `photo_mode.gd` camera for an optional pause-menu album.

**Check on hardware.** Repeat the same Cafe Row ride on Low and Medium at noon and dusk. Compare frame-time p95, draw calls and entrance visibility with identical traffic and camera paths. Check the route in both directions with guidance off. Existing software-renderer results cannot predict laptop or phone performance.

**Visual references.** [Rockstar North’s Aaron Garbut on GTA IV and V](https://www.gamesradar.com/games/grand-theft-auto/the-making-of-gta-5-how-the-gta-6-predecessor-helped-rockstar-pave-the-way-for-its-return-to-vice-city-with-jason-and-lucia/) describes the weight of real-time shadows in IV and longer-range lights and shadows in V. [Rockstar’s GTA VI gallery](https://www.rockstargames.com/VI/media/screenshots) includes Port Gellhorn for coastal street composition. Use original Harbor End geometry and art.

## A living plaza and a quiet screen

These are follow-up proposals. A good first scene is Old Mill Square at 6 PM. Jules can tell where to skate, who uses the ledge and what happened there earlier without opening a menu.

- **Show who was here.** [Kenshi’s developers](https://lofigames.com/about/faq/) describe characters pursuing their own goals. In `town_roster.gd`, Kip already visits the plaza ledge at 10 AM, Tideline at 2 PM and the plaza again at 6 PM. Give him a recognizable coral shirt and cyan board stripe. After he visits, leave a fresh wax streak along the ledge. Derive it from the scheduled visit so it survives a trip indoors. Reserve the glowing edge for route view. Keep the ledge usable all day.
- **Give the phone a purpose.** [GTA IV](https://www.gamespot.com/reviews/grand-theft-auto-iv-review/1900-6202100/) uses calls for plans and computers for local sites. [GTA V](https://www.rockstargames.com/community-resources/online-comms-privacy) puts a camera in the phone. Once Jules has the phone in `day_one.gd`, let an invitation link to a fictional CampusOS club page with the next meetup time. Use `PhotoMode.save_picture()` for a local album. Hide controls before capturing, wait one rendered frame and restore them even if saving fails. Show “Saved to album” only after success. A board with a chosen deck and scuffed tail gives Jules a recognizable personal ride while he has no license.
- **Write down the consequence.** [BitLife](https://apps.apple.com/us/app/bitlife-life-simulator/id1374403536) builds a life from short, cumulative decisions. In Pause, use `DaySummary.collect()` and the saved people log to show one dated sentence per outcome. For example, “Thursday · Wren got her ID back and offered to join tonight’s Dive.” Store the event once, then play one optional chime. Keep the detailed record available when muted.

**Visual checks.** At 1280 × 720 and on a wide phone, approach the ledge with route view off. Verify the lip stays visible between the touch controls, the subtitle and any caption. Use the safe margins from `TouchControls._compute_inset()`. Revisit while Kip is away and after sunset. Confirm the wax remains readable, the clock advances normally, and the scene needs no permanent progress bars.

## References for the opening

- [Nobody – The Turnaround](https://store.steampowered.com/app/1810580/Nobody__The_Turnaround/) suggests a way to connect training to everyday work. Jules can practice precision both at a cabinet and in math class.
- [Saints Row](https://www.gamespot.com/articles/saints-row-single-player-hands-on/1100-6154496/) and [Saints Row 2](https://www.saintsrow.wiki/wiki/Crib_Customization) informed two different questions. What makes a player return home? What changes there when they do? For Jules, the kitchen table gains both keepsakes and a place to invite a friend.
- [Saints Row: The Third](https://ztgd.com/reviews/saints-row-the-third-genki-bowl-vii/) is a reference for distinct short activities. Here each activity owns its rules and score. The same character keeps the skills earned across them.

See the [playtest route](../../godot_slice/docs/design/skills_and_home.md).
