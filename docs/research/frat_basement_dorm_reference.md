# The frat-house basement dorm: reference and design

Peyton, Fri Dec 4, 2026 (PT). Comes from Issac's decision on Dec 4: "he lives under the frat house in the basement dorm." Research covers Bully's campus, real basements, and the film *Accepted*. Facts are cited in MLA style. Anything I couldn't check against a source is marked **UNVERIFIED**.

## Canon updates needed (C05, nothing edited yet)

These lines still put the basement under the gym. Change them when the chapters are next revised. Paths are under `Chapters/01_Arrival/` unless shown otherwise.

| File:line | What it says now | Suggested direction |
|---|---|---|
| `00_Overview.md:13` | "a decommissioned frat basement under the gym" | "the basement dorm under an old frat house" |
| `00_Overview.md:24` | Section title "Gym Basement Dorm" | "Frat House Basement Dorm" |
| `01_Intro.md:7` | "a gym with a forgotten basement…" | Move the forgotten basement to the frat house in Harbor End |
| `01_Intro.md:34` | Hook: "…a decommissioned basement under the gym" | "…the basement under a shut-down frat house" |
| `02_Prologue.md:65` | "the unlisted gym-basement slot" | "the unlisted frat-basement slot" |
| `02_Prologue.md:82` | Switch `GymBasement_Unlisted` | `FratBasement_Unlisted` |
| `02_Prologue.md:94` | "The gym-basement 'unlisted' switch" | "The frat-basement 'unlisted' switch" |
| `04_Arrival_Action.md:34` | "The path to the gym basement…" | "The path to the frat house…" |
| `06_Gym_Basement_Dorm.md:1` | Title "Gym Basement Dorm" | Rename the file and title (file renames can wait for Gamer Grok's slice names) |
| `06_Gym_Basement_Dorm.md:3` | "decommissioned frat space under the gym" | "the basement of a decommissioned frat house" |
| `06_Gym_Basement_Dorm.md` Beat 06.1 | "gym service alley", "gym-class thumps above" | Outside stair down the side yard; party thumps from the frat above |
| `06_Gym_Basement_Dorm.md` Greybox | "(gym slab above)", 22 × 16 m | The house above is wood-framed, so ceilings are joists, not slab. A 22 × 16 m footprint is large for a house; see the plan below |
| `08_Campus_Tour.md:23` | Ski points at "the gym, the service alley, the low basement windows…" | Ski points at the frat house's porch, the side-yard stair, and the window wells |
| `08_Campus_Tour.md:32` | "pointing shot at the gym basement" | "pointing shot at the frat house" |
| `09_Roof_Sneak_In.md:10` | Hatch on "the gym roof," a loft that drops to the basement | Needs a rethink. Ideas: the frat's coal chute or laundry chute, or an attic-to-basement dumbwaiter |
| `07_Cutscenes_and_Assets.md:27` | `CS_01_DormPoint` "Ski points out the gym basement" | "…the frat house" |
| `07_Cutscenes_and_Assets.md:95` | `L_GymBasement` level | `L_FratBasement` (Gamer Grok's call for the slice) |
| `docs/research/dorm_purchase_props_spec.md:11` | "decommissioned frat space under the gym" | "basement under the frat house" (Peyton can fix this one) |
| `docs/writing/01_moving_day_couch.md:13` | Notes the "gym basement" vs dorm conflict | Can now say "frat basement" |
| `docs/writing/00_INDEX.md:37` | "Dorm or gym basement (C05/C12)" | C05 is settled. C12, the moving-day start, is still open |

`docs/designs/`: no hits. I logged that in `safe_fixes_for_gamer_grok.md` under C05.

The roof sneak-in in section 09 is the biggest ripple, since that whole entrance was built on the gym roof. Issac or Chief of Staff should pick a new way in. The coal-chute idea is the funniest and fits an old house.

---

## A. Bully: how Bullworth is laid out

**Facts (sourced):**
- Rockstar Vancouver made *Bully*, released Oct 17, 2006. It's set in Bullworth, a fictional New England town. The campus is neo-Gothic, modeled on schools like Fettes College in Edinburgh. The school is where the game starts, and the rest of town opens up as the story goes on ("Bully (Video Game)").
- The town has four districts: Bullworth Town (shops), Old Bullworth Vale (mansions, beach, funfair), New Coventry (run-down tenements) and Blue Skies Industrial Park (factories, docks, trailer park). Happy Volts Asylum sits between Blue Skies and the school ("Bully (Video Game)").
- The campus takes up about 16% of the town. Blue Skies is to the east and the bay to the west. The boys' and girls' dorms are the two northernmost buildings, by a gate. The main building sits in the middle, with the parking lot and auto shop to the west and the library to the east. South of it is a fountain courtyard, with Harrington House to the east. This courtyard is where rival cliques run into each other most, and the principal's office window looks out over it. Farther south are the gym and football field, then the old observatory and back paths to Blue Skies ("Bullworth Academy").
- The school gates stay locked through Chapter I, much like GTA's locked islands ("Bullworth Academy").
- Harrington House is the Preppies' building. It has three floors with tiered balconies, frat paddles and knight's armor on the walls, and a greenhouse on top. No bedrooms are shown, so it may be just "an elaborate fraternity building." A climbable tree behind it leads to a hidden path to the gym ("Harrington House").
- The boys' dorm is a filthy one-story building to the left of the main gate. It has a rec room with a static-only TV, a sofa, a soda machine, an arcade cabinet and a poker table. There are 8 rooms, but only Jimmy's can be entered. No staff patrol it, so fights break out there. It was first planned with two floors, and a cut feature locked the doors at midnight so Jimmy had to climb in a window. A dumpster still sits under a window out back ("Boys' Dorm").
- **Jimmy's room** is the first safehouse. There you save, sleep till morning and change clothes. A chemistry set shows up after Chemistry 1 and gets better with each class. Trophies from missions appear in the room. And if someone chases Jimmy in, they give up ("Boys' Dorm").
- **Curfew** starts at 11 p.m. Being out after that adds to the trouble meter, and Jimmy passes out at 2 a.m. If he's caught on campus, he's sent back to the dorm ("Curfew").

**Why it works (my analysis, not a source claim):** it's dense, since nine main buildings fit on a campus you can walk in a minute or two. The paths loop: the gate leads to the dorms, then the main hall, the courtyard and the gym, and back paths return you to the gate. Shortcuts like Harrington's tree and the back paths reward you for knowing the map. The bedroom is a true safe zone, and curfew gives each day an ending.

**UNVERIFIED:** exact map size in meters or km. I couldn't find a reliable source. Upgrading the room beyond the chemistry set, trophies and clothes is also unverified.

**What to take for Harbor End:** the frat basement is Jules's Jimmy's room. It's the save point, closet and trophy wall, and a place where chasers give up. The frat's party floor upstairs plays the role of Bully's rec room. The quad plays the fountain courtyard, the busy spot where crews run into each other. Use a soft curfew: the RA notices after 11, and Jules passes out at 2 a.m. You can sneak in through the coal chute after hours, which echoes Bully's cut window entry.

## B. Real basements, and a plan for the frat house

**Facts (sourced):**
- Under the model US house code (IRC R310), any basement with living space and every bedroom needs an escape opening. The window must open at least 0.53 m² (5.7 sq ft), or 0.46 m² (5.0 sq ft) at ground level. It must be at least 61 cm (24 in) tall and 51 cm (20 in) wide, with the sill no higher than 1.12 m (44 in). It has to open from inside without keys or tools. A window well below ground must be at least 0.84 m² (9 sq ft) and 91 cm (36 in) in each direction, and it needs a fixed ladder if it's deeper than 1.12 m (Charter Township of Delta; Plan7 Architect). The reason is that firefighters in gear need to get in and people need to get out. Every room used for sleeping needs its own (LegalClarity).
- Ceilings in living rooms must be at least 2.13 m (7 ft), and at least 1.93 m (6 ft 4 in) under beams and ducts (IRC R305.1, per PlanCaliber).
- **A basement apartment versus a finished basement:** Seattle calls a legal basement apartment an attached accessory dwelling unit (AADU). It needs living, sleeping, kitchen and bathroom space, plus a lockable entrance separate from the main door. If it's carved out of an existing house, it needs fire and sound separation from the main house (Seattle Department of Construction and Inspections, *Tip 116A*). Units built without permits are "illegal units." The city can fine owners and make them stop renting the unit ("Illegal Living Units").

**What's common but not sourced here (UNVERIFIED, general knowledge):** older Pacific Northwest houses from the 1900s to 1940s often have partly underground basements with concrete floors, exposed joists overhead, a furnace or old oil-tank room, a sump pump in a pit, and damp walls from the wet winters. Many old Greek houses have a basement party room or chapter room. I didn't find a source for a typical frat-house basement layout.

**Jules at 1.8 m:** a 2.13 m ceiling leaves about 33 cm over his head. A 1.93 m beam leaves 13 cm, so he ducks out of habit. Old basements often sit below today's code, around 1.9 to 2.0 m (UNVERIFIED for any specific house). That's good for a recurring head-bonk joke.

**Proposed frat house, "Kappa Theta Omicron" (placeholder letters)** (a two-and-a-half-story wood-framed house plus basement, about 14 × 11 m):
- **Ground floor (the frat):** porch, front room, party room right above Jules's bedroom (the bass thumps come straight down), kitchen, and the inside stair down behind a door marked "MECHANICAL – KEEP OUT."
- **Upper floors:** frat brothers' rooms and a bathroom. That bathroom is right over Jules's kitchenette, so that's where the leak comes from.
- **Basement (Jules's dorm), about 13.5 × 10.5 m inside:**

| Zone | Size (m) | Notes |
|---|---|---|
| Outside stair (side yard) | 1.1 wide, 9–10 steps down | Jules's own lockable door, like a legal basement apartment's separate entrance. Puddles when it rains |
| Inside stair (to the frat) | 0.9 wide, steep | Locked from his side. Controls how much of frat life gets in |
| Utility / furnace / sump | 3.0 × 3.0 | Furnace, water heater, breaker panel, sump pit. The water cutscene goes here |
| Bathroom | 2.4 × 2.0 | Shower stall. Pipes knock when the frat showers |
| Bedroom | 3.6 × 3.3 | Needs an egress window: about 0.6 × 0.9 m opening, sill about 1.0 m, and a window well with a ladder. This is also the after-curfew way in |
| Main room / ring | 7.0 × 5.0 | Exposed joists about 2.0 m up, with a beam at about 1.9 m (duck). Clubhouse and fight-club floor |
| Old chapter room | 4.5 × 4.0 | Locked at first. Paddles, a bust of Zeus with a traffic cone on it, an old charter. Cleaning it out unlocks founding the frat |
| Kitchenette | 3.0 × 2.0 | Under the upstairs bathroom: leaks |
| Storage / coal chute | 2.0 × 1.5 | Old coal-chute door outside, the secret way in (replaces the gym roof hatch) |

**How the frat upstairs affects him:** noise from party nights (Thu–Sat) drops sleep quality unless he's done the soundproofing upgrade. Leaks from the upstairs bathroom drip a bucket timer in the kitchenette. Upstairs foot traffic shakes dust from the joists. The bright side: free leftover pizza from the stairs, and the frat brothers are a ready source of favors and recruits.

## C. *Accepted* (2006) and a rehab system

**Facts (sourced):** *Accepted* (2006) was directed by Steve Pink and stars Justin Long as Bartleby Gaines ("Accepted (Film)"). What the plot summary supports, in order:
1. Every college turns Bartleby down. To please his father, he invents the South Harmon Institute of Technology, along with friends Rory, Hands and Glen.
2. His friend Sherman builds the website. They hire Sherman's uncle, Ben Lewis, a former philosophy professor, to pose as dean.
3. They **lease an abandoned psychiatric hospital** near Harmon College and **fix it up just enough** to look like a campus.
4. The website automatically accepts everyone who applies, so real students show up. Bartleby lets them believe it's real.
5. He lets the students **make up their own classes**, from cooking and woodcarving to skateboarding, meditation and psychokinesis.
6. Harmon's dean wants to buy the land, but Bartleby won't give up the lease.
7. The school is exposed and shut down. Sherman files for accreditation with the Ohio Department of Education.
8. At the **hearing**, Bartleby's standard answers fall flat, but his speech wins **one year of probationary accreditation**.
9. After **a lot of renovation**, the school reopens with new students and certified instructors ("Accepted (Film)").

**UNVERIFIED:** scene-by-scene rehab details like who painted what, the "Harmon" sign, or a skate ramp. The plot summary only says "superficially renovate" and, later, "extensive campus renovations." Exact dialogue is also unverified. Don't quote the film.

**Note:** the film's building is a psychiatric hospital. For our tone, don't make the game's big building an asylum. Make it an **old armory / knights' drill hall** or a **shut-down planetarium**. Both are on-theme, with knights and sci-fi, and neither is creepy.

### Rehab system: "From Wreckage to Olympus"

The idea: Jules starts with a ruin and builds a home, a crew and finally a "campus" out of it. Each stage takes **materials** (found, bought or scavenged), **favors** (from friends) and a **check**, then unlocks something. Every stage ends with an inspection gag, a nod to *Accepted*'s hearing.

| # | Stage | Needs | Who helps | Unlocks | Fable-style joke |
|---|---|---|---|---|---|
| 1 | **Muck Out** (the basement) | 6 trash bags, a mop, 1 favor | Ski | Bed save point, sleeping alcove | Ski pulls out a 2009 pizza box: "Carbon-date it. Could be a relic." |
| 2 | **Let There Be Light** | Breaker fuse, 3 bulbs, an extension cord | Amari (ex-electrician's kid; placeholder) | Lights, the PC rig corner (props spec) | Flip the breaker and the frat's karaoke machine starts upstairs. Every time. |
| 3 | **Tame the Waters** | Pipe wrench, plumber's tape, sump pump part | Holland | Shower, the water cutscene, and the leak bucket goes away | A drip "oracle" that only says "plink." Jules: "Delphi had better customer service." |
| 4 | **The Chapter Room** | Crowbar, old charter, 3 recruits | Amari, Holland, Ski | Found the frat, the clubhouse and quest board | The bust of Zeus in a traffic cone becomes the house mascot. Nobody remembers voting. |
| 5 | **Hush the Revelers** (soundproofing) | Egg-crate foam, rugs, a favor from the frat president | A frat brother (new NPC) | Better sleep, a study bonus | The frat agrees to "quiet hours." Quiet hours are 4:00 to 4:05 a.m. |
| 6 | **The Coal Chute Gate** | Hinges, paint, a lock | Ski | A secret entrance with no curfew trouble | Jules gets stuck halfway. "This is a tactical pause." |
| 7 | **The Armory** (big building, act 2) | Signed lease, a website (CampusOS lab), 5 favors | Mara (paperwork), whole crew | A clubhouse in town, classes students design themselves | The first class signup is "Jousting (with mops)." It fills in four minutes. |
| 8 | **The Hearing** | An evidence notebook (reuses the last-bus essay hearing) | Everyone | Probation status, then the armory opens for good | The inspector asks for a fire plan. Jules points to the egress window: "Up and out. Like Icarus, minus the ending." |

Keep the humor warm and goofy. No dark magic: the "gods" here are mascots, statues and jokes.

## D. Top 10 things to build

1. **Rename the location in the docs:** frat-house basement (Canon updates table above). Docs only. Gamer Grok handles the slice.
2. **Basement greybox at 13.5 × 10.5 m**, from the table in B, replacing the 22 × 16 m gym plan in `06_Gym_Basement_Dorm.md`.
3. **Head-bonk beam** at 1.9 m, with Jules's ducking animation. A cheap, repeatable laugh.
4. **Bed save point with a trophy shelf** (Bully's Jimmy's room). Hooks into the props in `dorm_purchase_props_spec.md`.
5. **Rig corner** in the main room, using the same slots as `dorm_purchase_props_spec.md` and the desk clutter from `real_room_reference.md`.
6. **Rehab stages 1–4** as a phone checklist, merged with the 06.4 cleanup list (they're nearly the same tasks).
7. **Party-noise system:** Thu–Sat thumps from upstairs that lower sleep. Soundproofing (stage 5) fixes it.
8. **Leak bucket timer** under the upstairs bathroom: a small chore loop.
9. **Egress window plus coal chute** as the after-curfew ways in, replacing the gym roof hatch in section 09.
10. **The hearing scene**, reusing the evidence notebook from the last-bus essay in `first_playable_gameplay_brief.md`, for the rehab payoff.

## From Issac's own themes

Some of his imagery fits this place, retold here in my own words: a raft built from cut logs, then a city built from what you carry home, and old gods falling while new ones rise. The basement is the raft: rough, his, and built from scraps. The armory is the city. The plaster Zeus going from a frat joke to the crew's mascot is the old god making way for the new.

## Works Cited

"Accepted (Film)." *Wikipedia*, Wikimedia Foundation, [en.wikipedia.org/wiki/Accepted_(film)](https://en.wikipedia.org/wiki/Accepted_(film)). Accessed 4 Dec. 2026.

"Boys' Dorm." *Bully Wiki*, Fandom, [bully.fandom.com/wiki/Boys'_Dorm](https://bully.fandom.com/wiki/Boys%27_Dorm). Accessed 4 Dec. 2026.

"Bullworth Academy." *Bully Wiki*, Fandom, [bully.fandom.com/wiki/Bullworth_Academy](https://bully.fandom.com/wiki/Bullworth_Academy). Accessed 4 Dec. 2026.

"Bully (Video Game)." *Wikipedia*, Wikimedia Foundation, [en.wikipedia.org/wiki/Bully_(video_game)](https://en.wikipedia.org/wiki/Bully_(video_game)). Accessed 4 Dec. 2026.

Charter Township of Delta. "Emergency Escape and Rescue Openings, Section R310." *Delta Township Building Department*, [PDF](https://cms9files.revize.com/deltatwpmi/Document_Center/Department/Building/Residential%20Building%20Information%20&%20Safety/Escape-Openings.pdf). Accessed 4 Dec. 2026.

"Curfew." *Bully Wiki*, Fandom, [bully.fandom.com/wiki/Curfew](https://bully.fandom.com/wiki/Curfew). Accessed 4 Dec. 2026.

"Egress Window Calculator: IRC Size Requirements for Bedrooms and Basements." *Plan7 Architect*, [plan7architect.com](https://plan7architect.com/egress-window-calculator-cla1/). Accessed 4 Dec. 2026.

"Emergency Escape and Rescue Openings: Code Requirements." *LegalClarity*, [legalclarity.org](https://legalclarity.org/emergency-escape-and-rescue-openings-code-requirements/). Accessed 4 Dec. 2026.

"Finished Basement Floor Plans." *PlanCaliber*, [plancaliber.com/basement-floor-plans](https://www.plancaliber.com/basement-floor-plans). Accessed 4 Dec. 2026.

"Harrington House." *Bully Wiki*, Fandom, [bully.fandom.com/wiki/Harrington_House](https://bully.fandom.com/wiki/Harrington_House). Accessed 4 Dec. 2026.

Seattle Department of Construction and Inspections. "Illegal Living Units." *Seattle.gov*, [seattle.gov/sdci](https://www.seattle.gov/sdci/codes/common-code-questions/illegal-living-units). Accessed 4 Dec. 2026.

---. *Tip 116A: Establishing an Accessory Dwelling Unit (AADU)*. City of Seattle, [PDF](https://www.seattle.gov/DPD/Publications/CAM/cam116A.pdf). Accessed 4 Dec. 2026.
