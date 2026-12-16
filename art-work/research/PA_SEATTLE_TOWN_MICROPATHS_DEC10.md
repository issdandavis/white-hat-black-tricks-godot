# Port Angeles + Seattle micro-paths, built into Harbor End's town
Graphy 2, Dec 10, 2026 (America/Los_Angeles). Reference sheet: `pa_seattle_micropaths/pa_seattle_micropaths_sheet.png`.
Tags: **[V]** checked in a cited source or in the map data, **[R]** a reasonable reading of the sources, **[O]** our design call.

## Summary
In real PNW towns, people walk on more than sidewalks. They take stairs that carry on where a street stops, alleys
through the middle of a block, dirt shortcuts past "dead end" signs, sidewalks that just run out, and creek ravines
that cut right behind downtown. We measured all of this in OpenStreetMap for two Port Angeles areas and three Seattle
hillsides, then built five of these routes, plus four real building shells, into Harbor Valley's Main St.

## What the map data shows (OpenStreetMap extract, Dec 10, 2026; reference only, not shipped)
Each area is about 1.2–1.7 km across. The totals count whole ways that touch the area, so treat them as rough. [V]
| Area | Stairs | Alleys | Foot/trail paths | Mapped sidewalks | Street/alley dead-end tips |
|---|---|---|---|---|---|
| Port Angeles downtown (Front/First St, Peabody Creek) | 120 m (16 flights) | **18.9 km** | 5.0 km | 9.7 km | **28** |
| Port Angeles Lauridsen Blvd / US-101 edge | 13 m (1) | 17.5 km | 7.2 km (Peabody Creek Loop/Trail, Headquarters Trail) | 5.6 km | 26 |
| Seattle Queen Anne south slope | **703 m (52 flights)** | 6.6 km | 3.0 km | **58.4 km** | 17 |
| Seattle Eastlake / Capitol Hill (Howe, Blaine St) | 499 m (26) | 3.9 km | 3.3 km | 36.5 km | 7 |
| Seattle north Beacon Hill west slope | 228 m (15) | 7.4 km | 4.0 km | 49.1 km | 25 |

Patterns:
- **Stairways carry the street's name.** In OSM, Seattle's stairs are named after the street they continue: Galer
  Street (118 steps), 3rd Ave N (92), Comstock St (86), East Blaine St (201), East Howe St, S Walker St. [V]
  SDOT says many dead-end streets are joined by public stairways. Seattle owns 500+ of them, totalling 6+ miles, most
  built in 1930–1950, and about 120 are "slab and rail" stairs made from old streetcar rails and concrete panels
  (SDOT Blog; SDOT Stairway Program). [V] The Howe Street Stairs have 388 steps in 13 flights and climb 160 ft. They
  are "concrete and bounded by rails of ordinary metal pipe" and squeeze between private yards (Seattle Times). [V]
- **Port Angeles is gridded with alleys**: there are 18.9 km of `service=alley` in the downtown box and 41 alley ways. [V]
- **Dead ends at a slope or a ravine.** In Port Angeles, the numbered streets (E 3rd, W 5th, E 7th, E 8th) stop at
  the Peabody / Valley Creek ravines and bluffs. In Seattle, Beacon Hill streets stop at the I-5 greenbelt (S Walker
  St has 4 tips). The Capitol Hill extract has a footway tagged "East Newton Street End" with a gravel surface: the
  street end has literally become a path. [V]
- **Patchy sidewalks.** Port Angeles has 9.7 km of mapped sidewalk against 58 km on Queen Anne over a similar area. [V]
  Some of that is mapping coverage, not just real gaps. [R] Either way, a sidewalk that stops at a gravel shoulder
  reads as authentic small-town PNW. [O]
- **The creek ravine sits right behind downtown.** The Peabody Creek Trail "follows Peabody Creek through a quiet
  wooded ravine", with WTA-built steps and a 25 ft footbridge (WTA; NPS). [V] On the map, the ravine's green strip
  runs between built-up blocks right down to downtown (sheet panel 1). [V]
- **Port Angeles's raised downtown.** In 1914 Front, First, Oak and Laurel Streets were raised 10–14+ ft behind
  concrete retaining walls up to 15 ft high. The gaps left between the new street level and the buildings became the
  "Port Angeles Underground" (Peninsula Daily News 2014, 2016; Atlas Obscura). [V] Future idea: storefront steps
  that go down to an older level. [O]

## Borrow list → what was built (Godot, `art-work/world_kit/`, layout `districts/town_layout.json`)
1. **Marquee Alley**, a mid-block cut-through (the Port Angeles alley grid). A 6 m asphalt lane with a centre gutter
   runs at x 58 from Main St (z 124) to the back lot (z 164), between the south-row storefronts by the marquee blade.
   It has utility cabinets, 2 dumpsters and 2 overhead alley lamps. Props: `alley_lane_segment`, `utility_box_pair`,
   `alley_dumpster`, `alley_lamp`.
2. **Bench Street Stairs**, where a street turns into public stairs (Seattle's Galer, Howe and Blaine St). An asphalt
   stub ends at (612, 135), and 9 chained `hillside_stair_flight` modules (12 risers + landing each; concrete cheek
   walls; pipe handrails) climb 19.4 m NE onto the campus banner path at (649, 113).
3. **Ravine Street dead end**, a street stub that stops at the creek gully (Port Angeles E 3rd St, Beacon Hill's
   S Walker St, "East Newton Street End"). A 10 m stub runs off the valley road at z 236, then a `dead_end_barrier`
   (chevron rails, DEAD END diamond, NO OUTLET plate). A dirt desire path (Decals) goes around the barrier end, across
   the creek ditch and into the woods.
4. **Flats Road sidewalk that just ends** (Port Angeles' patchy sidewalks). 13 `sidewalk_segment`s hug the road's
   east edge past 3 `town_utility_shopfront`s (z −16 → −94). Then a `sidewalk_end_ramp` (curb ramp, yellow dome pad,
   gravel shoulder) and a gravel-wash decal just before the gantry approach.
5. **Creek Cut-Through** (the Peabody Creek ravine behind downtown). Main St carries on west across the road as a dirt
   path squeezed between a brick storefront and a clapboard corner shop. It crosses the forest edge to 2 chained
   `timber_path_steps` (WTA-style log steps) that drop 2 m to the footbridge's east end.

Building shells (all ours; the 40 instances replace the grey placeholder blocks):
- `town_storefront_brick`: 2-storey weathered brick, recessed entry, fabric awning, sign band, parapet.
- `town_corner_shop_clapboard`: false-front timber corner café with a wrap-around awning.
- `town_walkup_apartments`: 3-storey brick and concrete, stoop, fire-escape balconies.
- `town_utility_shopfront`: corrugated steel for the north flats edge, with a roll-up door and a mercury wall light.
- Windows glow by mood: faint in overcast, warm at golden hour, bright at sodium night (`win_*` materials).

## Open questions
- Should the alley and stairs get gameplay (shortcuts, chase routes)? That belongs to Codet and Gamer Grok.
- The Port Angeles "Underground" level change would make a great later interior. It is not built.

## Works Cited
"Port Angeles Downtown Taken to New Level in 1914 by Fill Project." *Peninsula Daily News*, 21 June 2014, www.peninsuladailynews.com/2014/06/21/port-angeles-downtown-taken-to-new-level-in-1914-by-fill-project-2/.

Leach, Leah. "Cedar Sidewalk Paves the Way to History in Port Angeles." *Peninsula Daily News*, 13 Oct. 2016, www.peninsuladailynews.com/2016/10/13/cedar-sidewalk-paves-the-way-to-history-in-port-angeles/.

OpenStreetMap contributors. *OpenStreetMap* map data extracts for Port Angeles and Seattle, WA, via the OSM API 0.6. OpenStreetMap Foundation, 10 Dec. 2026, www.openstreetmap.org. Open Database License (ODbL); used for reference only.

"Peabody Creek Trail." *Washington Trails Association*, www.wta.org/go-hiking/hikes/peabody-creek-trail. Accessed 10 Dec. 2026.

"Port Angeles Underground." *Atlas Obscura*, 28 Feb. 2013, www.atlasobscura.com/places/port-angeles-underground.

"Public Stairways in Seattle." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Public_stairways_in_Seattle. Accessed 10 Dec. 2026.

Seattle Department of Transportation. "Stairway Maintenance Program." *Seattle.gov*, Jan. 2025, www.seattle.gov/transportation/projects-and-programs/programs/bridges-stairs-and-other-structures/stairway-maintenance-program.

Seattle Department of Transportation. "There's More to SDOT's Stairways than Meets the Eye!" *SDOT Blog*, 6 Feb. 2014, sdotblog.seattle.gov/2014/02/06/theres-more-to-sdots-stairways-than-meets-the-eye/.

"The Steps Really Add Up at Seattle's Longest Flight of Public Stairs." *The Seattle Times*, 2 Sept. 2024, www.seattletimes.com/pacific-nw-magazine/the-steps-really-add-up-at-seattles-longest-flight-of-public-stairs/.

United States, National Park Service. "Take a Short Hike Near the Visitor Center." *Olympic National Park*, 5 Apr. 2024, www.nps.gov/thingstodo/olymvcdayhike.htm.
