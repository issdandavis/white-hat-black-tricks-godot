# Port Angeles as an inspiration library: scale map + two layout options for Harbor End
Graphy 2, Fri Dec 11, 2026 (America/Los_Angeles). Follows the research-for-game-dev skill.
Tags: **[V]** checked in a cited source or measured in map data, **[R]** a fair reading of sources, **[O]** our design call.

**Images (all made in code; real data is OpenStreetMap, ODbL, reference only, never shipped):**
- `pa_scale_map/pa_game_map.png`: **Variant A, Harbor Front** (recommended): districts, landmarks, activities, routes.
- `pa_scale_map/pa_game_map_variant_b.png`: **Variant B, Bluff Town**, the cheap option that keeps the current kit.
- `pa_scale_map/pa_real_vs_game_overlay.png`: real Port Angeles at true scale with our 2×2 km box on it, next to the game map, with arrows showing how far each place moved.
- Scripts: `pa_scale_map/{pa_layout.py, render_maps.py, propose_json.py, make_table.py}` and `osm/{geocode.py, fetch_tiles.py, parse_tiles.py}`. The OSM tiles are cached in `osm/tiles/` (do not ship them).
- Proposal for Codet: `studio/handoff/codet/pa_scale_update/` (see its `note.md`).

## 0. The short version
- **Port Angeles is a menu, not a blueprint.** Issac said the photos are options, so nothing here has to match. We keep the six things that make PA feel like PA: **a bluff over a working harbour, a pier with a lookout tower, a ferry that leaves for another country, forested ravines cutting right through town, a gridded downtown climbing the hill, and snowy mountains behind everything, plus the long spit that shelters the harbour.** Everything else can be rearranged, merged, or invented for play.
- **Compression.** Use **one squeeze for the spaces between places, and keep the places themselves at real size.** Downtown, the pier and the ferry stay close to 1:1. The gaps between places shrink about **1:3.5 to 1:5** (median 1:3.7 across the 7 places that are 1–3.5 km out in real life). Rockstar describes the same rule: the game map is "going to be a twentieth of that size", [V, Houser]. If "size" means area, that is **1:4.5 in length** [R, my reading]. PA's 27.7 km² of land at 1/20 is **1.4 km²**, which leaves about two-thirds of our 4 km² map for nature: ravines, marsh, spit and ridge.
- **Far things become backdrop, not walking.** Hurricane Ridge (29 km by road) becomes our existing **Gale Ridge** overlook, the Aethermoor threshold. That is a 1:20 cheat on purpose: you see the real ridge as the skyline, and you reach "our" ridge by a 1.6 km switchback skate road. Victoria, B.C. (37 km by ferry) becomes **Kestrel Isle** city lights on the horizon. **Cut:** the airport and the high school.
- **Codet's test box (x 0..120, z 0..80) stays clear in both variants.** Script check: 0 new items inside.

## 1. Real Port Angeles: facts that drive the layout
| Fact | Value | Source |
|---|---|---|
| City area | 37.63 km² total; **27.74 km² land**, 9.89 km² water | [V] Wikipedia (US Census Gazetteer) |
| Population | 19,960 (2020); est. 20,112 (2024) | [V] Wikipedia |
| Setting | North edge of the Olympic Peninsula, on the Strait of Juan de Fuca. Motto: "Where the mountains meet the sea." | [V] Wikipedia |
| Street plan | The federal town site was platted by the U.S. Army Corps of Engineers, and that plan "still exists today" (the "Second National City") | [V] Wikipedia |
| Downtown grid, measured | North–south streets (Cherry, Oak, Laurel, Lincoln, Chase, Peabody, Vine) are **156–174 m apart (about 160 m)**. East–west streets (Front, 1st, 2nd … 8th) are **about 113 m apart**. The grid is **rotated about 31°** to follow the shore. Front St to 8th St is about 900 m uphill. | [V] measured in OSM, Dec 11 |
| Alleys and stairs | 18.9 km of alleys and 16 stair flights in the downtown box | [V] our Dec 10 OSM study |
| Raised downtown | Front, First, Oak and Laurel were raised 10–14+ ft in 1914, which created the "Underground" | [V] Peninsula Daily News 2014 (Dec 10 doc) |
| Ediz Hook | A sand spit about **3 mi (4.8 km)** long, running NE. It shelters a deep natural harbour. The Coast Guard is at the tip; 1.5–2 mi of it is drivable, with beaches and views back to the mountains. | [V] Wikipedia "Ediz Hook" |
| The spit's origin | Built from Elwha River delta sediment. The Elwha dam removal is restoring that flow. | [V] Wikipedia "Ediz Hook" |
| Coho ferry | To Victoria, B.C.: about 90 min, 37 km, 2–4 round trips a day. The ship is 104 m long and carries 110 vehicles. | [V] Wikipedia "MV Coho" |
| Peninsula College | Opened on its present SE Port Angeles site in 1965: **75 acres (30 ha), 15 buildings**, including the first longhouse on a US community college campus. It has a student union (the PUB) with a theatre and gallery, and athletics teams called the Pirates. | [V] Wikipedia "Peninsula College" |
| Olympic Discovery Trail | A **rail trail**, 135 mi from Port Townsend to La Push. It runs along the PA waterfront (Nominatim tags City Pier as "Olympic Discovery Trail"). | [V] Wikipedia; [V] OSM |
| Hurricane Ridge | 5,242 ft (1,598 m); about 18 mi (29 km) by road; about 30–35 ft of snow a year; the lodge burned in 2023 | [V] Wikipedia "Hurricane Ridge" |
| Peabody Creek | Reaches the harbour **about 130 m from First & Lincoln**, and runs about 7 km south through a wooded ravine, past the park visitor centre | [V] OSM geometry |
| Mill | The paper mill (McKinley Paper) sits at the base of Ediz Hook | [V] Nominatim/OSM |

**Distances.** All are straight-line, from First St & Lincoln St (48.1190 N, 123.4300 W), using Nominatim and OSM positions [V]. They are in the table in §3.

**Respect note.** The Tse-whit-zen village and burial site sits at the base of the Hook [V, Wikipedia]. We do **not** put that site, or any tribal names or imagery, in the game. The longhouse idea stays out unless real tribal partners are involved. [O]

## 2. Two layout options (both are our own town, inspired by PA)
| | **Variant A: Harbor Front** (recommended) | **Variant B: Bluff Town** (cheap) |
|---|---|---|
| Big idea | Downtown sits **on the water**. Main St becomes "Front Street". The pier sits at the foot of a cross street, so you see the tower from Main St. | Keep the kit as built. Main St is the inland "upper town". The harbour is on the north flats, 700 m away down **Pier Rd**. |
| Terrain work | Carve a bay below y = −3 m (ground under 22 m only, so the hills stay as **natural bluffs**). Raise a 34 m-wide spit out of the existing marsh. Cut a mill terrace. | Flood the north band (z < −600) and raise a spit along the north edge. This is a small edit. |
| Spit | **Playable.** A skate/bike road from the river-mouth marsh to Hookline Light at (230, −690). The harbour mouth opens to the NE, between the tip and the east bluff, and that is the ferry lane. | The spit runs along the north edge, and the tip sits in the backdrop ring. |
| Mill and port | Moved to the bay's west shore (−560, −340), with its dressing translated as a block. | Stays where it is now, on the industrial flats (40, −430). |
| Why pick it | It feels like the photos: harbour, pier and mountains in one shot from Front St, and the fastest route to "golden hour on the water". | It costs almost nothing. It does make the downtown-to-water trip a commute rather than a view. |
| Risk | The road north of z −100 is cut. Flats Rd now ends at the ferry ramp, and the mill gets a new shore road. | Much less of the PA feel. |

Shared by both [O]:
- Harbor State College stays on its east hill. Real PC is SE and uphill of downtown, so the direction is the same.
- **Pebble Creek Ravine** is a narrow new green strip through town (x 235–295, z 160–640), inspired by Peabody.
- **Hollow Creek Ravine** is the existing wooded gully (Valley Creek is west of downtown, the same side as our gully).
- **Strait Valley Medical** sits between downtown and the campus, as OMC does in real life.
- **Cedar Park** (Lincoln Park analogue) is on the west hill.
- The existing **Bench St Stairs**, alley, dead end and creek cut-through all stay.

## 3. Landmark table: real distance vs game distance (distance from downtown / Main St centre (60, 112))
| Real place (reference) | Real distance from downtown | Variant A game spot (x, z) | A distance | A squeeze | A zone | Variant B game spot | B distance | B zone |
|---|---|---|---|---|---|---|---|---|
| City Pier + observation tower | 0.31 km | Lantern Pier + Gull Tower (150, -245) | 368 m | 1 : 0.8 | playable | (150, -700) | 817 m | playable |
| Coho ferry terminal (Black Ball) | 0.32 km | Strait Ferry dock (ferry to Kestrel Isle) (-95, -170) | 322 m | 1 : 1.0 | playable | (-160, -660) | 803 m | playable |
| Valley Creek estuary / ravine mouth | 0.71 km | Hollow Creek mouth (estuary pocket beach) (-240, -115) | 376 m | 1 : 1.9 | playable | (-260, -610) | 790 m | playable |
| Peabody Creek ravine (mouth at downtown; ravine runs ~2 km south to the park visitor center) | 0.13 km | Pebble Creek Ravine (green strip through town) (265, 380) | 337 m | 1 : 0.4 | playable | (265, 380) | 337 m | playable |
| Port Angeles Boat Haven (marina) | 1.82 km | Snug Harbor Marina (-380, -165) | 520 m | 1 : 3.5 | playable | (260, -640) | 778 m | playable |
| Paper mill at base of Ediz Hook (McKinley Paper) | 3.28 km | Hookbase Paper Mill + log yard (-560, -340) | 767 m | 1 : 4.3 | playable | (40, -430) | 542 m | playable |
| Ediz Hook tip (Coast Guard Air Station) | 2.83 km | Hookline Spit + Hookline Light (230, -690) | 820 m | 1 : 3.5 | playable | (700, -1060) | 1335 m | backdrop |
| Olympic Medical Center | 1.24 km | Strait Valley Medical (420, 190) | 368 m | 1 : 3.4 | playable | (420, 190) | 368 m | playable |
| Peninsula College | 2.39 km | Harbor State College (existing campus) (700, 120) | 640 m | 1 : 3.7 | playable | (700, 120) | 640 m | playable |
| Lincoln Park | 3.38 km | Cedar Park (pond, stumps, pump track) (-640, 60) | 702 m | 1 : 4.8 | playable | (-640, 60) | 702 m | playable |
| Olympic NP visitor center / Hurricane Ridge Rd start | 2.20 km | Ridge Visitor Center (Gale Ridge Rd start) (300, 640) | 580 m | 1 : 3.8 | playable | (300, 640) | 580 m | playable |
| Hurricane Ridge (visitor center), ~29 km by road | 17.26 km | Gale Ridge overlook (existing Aethermoor threshold) (-414, 802) | 837 m | 1 : 20.6 | playable | (-414, 802) | 837 m | playable |
| Fairchild Intl Airport | 5.56 km | — | — | — | cut | — | — | cut |
| Port Angeles High School | 2.21 km | — | — | — | cut | — | — | cut |
| Victoria, B.C. (ferry, 37 km) | 33.74 km | Kestrel Isle city lights (Victoria analog) (900, -1700) | 1997 m | 1 : 16.9 | backdrop | (900, -1700) | 1997 m | backdrop |

How to read the squeeze:
- Things within about 0.7 km of downtown stay near **1:1** or can even move a bit further out for breathing room. The Pebble Creek ravine is drawn as its centre point, and its north end is at Main St.
- The mid ring (1–3.5 km real) lands at **1:3.4–1:4.8**.
- The ridge and the island are **scenery cheats** (1:17–1:21).

## 4. Where real-world life happens (activity map; diamonds on the maps)
| Category | Places (Variant A coords; B differs only on the waterfront) |
|---|---|
| **College** | Classes, library and lecture halls on Harbor State Campus Hill (700, 120). The student-union-style hub (theatre, gallery, food) is a natural interior [O]. |
| **Jobs and trades** | Corner café barista shifts (−41, 129). Main St retail: record shop, thrift, hardware (75, 131). Hookbase Mill and port, dock hand and forklift (−560, −340). Snug Harbor Marina boat yard and bait shop (−380, −165). **Flats Rd auto shop**, the mechanic trade, using the existing utility shopfronts (−55, −60). Strait Valley Medical orderly or volunteer (420, 190). |
| **Hobbies** | Arcade on Main St (130, 128), where the 007-style big stakes arrive on the news and in the arcade, per the Dec 10 rule. All-ages venue and practice room (−8, 131). Pier fishing and crabbing (150, −240). |
| **Skate and movement play** | Pier plaza ledges (150, −90). Bench St Stairs (existing). Mill loading docks at night (−520, −300). **Gale Ridge Rd downhill** (300, 640) → overlook. Cedar Park pump track (−610, 80). |
| **Nature** | Ravine trails and footbridge (existing). Spit beach: driftwood, seals, sunsets (−20, −662). Marsh heron blind (existing). Gale Ridge overlook (existing). |
| **Movement routes** | **Strait Line Trail**, a rail-trail along the whole shore for walk, bike and skate (ODT-inspired). **Bus Route 1** loop: Main St → hospital → campus → pier → ferry → marina → mill → back. **Gale Ridge Rd** switchbacks for downhill skating. **Spit road**. Plus the existing alleys, stairs and ravine trails for walking. |

Travel times in Variant A (speeds from our `player.gd`: walk 1.5, jog 3.3, board about 8 m/s):
- Main St → pier is about 370 m: 4 min walk or 46 s on the board.
- Main St → campus is about 640 m: 7 min walk or 80 s on the board.
- Main St → spit tip is about 820 m straight-line, roughly 1.3 km by road: about 2.7 min on the board.

The town core stays inside the 0.4 km² target from `GAME_MAP_SIZES_DEC9.md`. [O, derived]

## 5. Fictional names (they keep the PA feel and copy nothing)
| Real (reference) | Ours |
|---|---|
| Port Angeles | **Harbor End** (existing) |
| Peninsula College | **Harbor State College** (existing) |
| City Pier + tower | **Lantern Pier** + **Gull Tower** |
| Coho ferry → Victoria | **Strait Ferry** → **Kestrel Isle** |
| Ediz Hook + Coast Guard | **Hookline Spit** + **Hookline Light** |
| Paper mill | **Hookbase Paper Mill** |
| Boat Haven | **Snug Harbor Marina** |
| Peabody Creek / Valley Creek | **Pebble Creek Ravine** / **Hollow Creek Ravine** |
| Olympic Discovery Trail | **Strait Line Trail** |
| Hurricane Ridge Road | **Gale Ridge Road**, up to the existing ridge overlook (Aethermoor threshold) |
| Olympic Medical Center | **Strait Valley Medical** |
| Lincoln Park | **Cedar Park** |
| Front St / Underground | **Front Street** (Variant A) / a future "Undertown" level change under the storefronts |

## 6. Borrow list → build notes (Godot 4.7, World Graphics Kit; Codet and Gamer Grok own the wiring)
1. **Sea plane plus bay carve.** `tools/terrain_build.py` gets a `--pa-variant A|B` carve step (exact edits are in the proposal JSON, under `pa_scale_proposal.terrain_edits`). Add a water plane at y −3 to `water_glb.py`. Effort: about 1 day.
2. **Waterfront props:** `pier_deck_segment_12m`, `pier_piling_pair`, `pier_observation_tower`, `ferry_ramp_and_terminal`, `seawall_rail_segment`, `light_station`, plus driftwood. All are original and go through `props_build.py`. Effort: about 1.5 days.
3. **Districts.** Three new districts (`harbor_front`, `strait_spit`, `pebble_ravine`), with renames and a moved mill in A. The JSON is ready and query-tested with `district_query.py`. Effort: drop-in.
4. **Town layout.** `town_layout.json` → `pa_scale_proposal.waterfront`: promenade, pier and ferry rectangles, 2 cross streets (Pier St, Ferry St) and a waterfront building row that reuses the existing shells. `town_builder.gd` needs a small reader for it. Effort: about 0.5 day.
5. **Skyline.** Kestrel Isle lights and Olympic-style snow peaks go on the backdrop ring mesh. Effort: about 0.5 day.

## 7. Open questions for Issac
1. **A or B?** I recommend A. It is what the photos feel like.
2. Should the spit be playable (A) or scenery only (B)?
3. Should the ferry be a real trip (load screen to Kestrel Isle, where "outside the town" news and city stakes happen), or only a skyline prop?
4. Which jobs matter first? Café, mill/port, marina, auto shop, retail or hospital: pick 2–3 for v1.

## 8. Unverified / not found
- I did not verify the exact City Pier tower height or the pier length; the game sizes are ours.
- Garbut's "we compress, we edit, we emphasise" quote is widely reported (Edge 2014 via Polygon), but I did not open the primary source. Only Houser's Guardian quote is used as fact.
- OSM sidewalk and stair coverage may be incomplete (see the Dec 10 doc).

## Works Cited
"Code Lyoko: Evolution." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Code_Lyoko:_Evolution. Accessed 11 Dec. 2026.

"Ediz Hook." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Ediz_Hook. Accessed 11 Dec. 2026.

Houser, Dan. "Grand Theft Auto 5: Rockstar's Dan Houser on Los Santos and the Future." *The Guardian*, 17 Sept. 2013, www.theguardian.com/technology/2013/sep/17/grand-theft-auto-5-gta-dan-houser-interview.

"Hurricane Ridge." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Hurricane_Ridge. Accessed 11 Dec. 2026.

"MV Coho." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/MV_Coho. Accessed 11 Dec. 2026.

"Olympic Discovery Trail." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Olympic_Discovery_Trail. Accessed 11 Dec. 2026.

OpenStreetMap contributors. *OpenStreetMap* map data for Port Angeles, WA (API 0.6 /map tiles, 48.085–48.150 N, 123.525–123.385 W) and Nominatim geocoding. OpenStreetMap Foundation, 11 Dec. 2026, www.openstreetmap.org. Open Database License; reference only.

"Peninsula College." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Peninsula_College. Accessed 11 Dec. 2026.

"Port Angeles, Washington." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/Port_Angeles,_Washington. Accessed 11 Dec. 2026.

"Port Angeles Downtown Taken to New Level in 1914 by Fill Project." *Peninsula Daily News*, 21 June 2014, www.peninsuladailynews.com/2014/06/21/port-angeles-downtown-taken-to-new-level-in-1914-by-fill-project-2/.

Internal: `GAME_MAP_SIZES_DEC9.md` (2×2 km, 0.4 km² core, Warhorse "cut empty strips"), `PA_SEATTLE_TOWN_MICROPATHS_DEC10.md`, `SINGLE_LANDSCAPE_DISTRICTS_DEC9.md`, `ACADEMY_GODFATHER_ORIGINS_ART_DEC10.md`.
