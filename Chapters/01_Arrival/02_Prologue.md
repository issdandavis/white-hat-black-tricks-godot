# Chapter 1 / Section 02 — Prologue (Hack and Cyberspace)

First-person start. Jules is already in the car, on the road to Harbor State. By the end of this section the housing assignment is locked, a fictional faculty-chief / CSSID title is planted on HarborNet, a bonus tier is stored, and the car is pulling down the same path the player just flew over.

All of this happens on a fictional HarborNet housing portal and a fictional campus backbone. There is no real website, no real exploit, and no payload. Verbs are: look, tap, fly, throw switches, hit timed prompts, fill in a housing form, and play a short, fictional "letterhead" beat in which in-game agents turn Jules's prompts into pictures and scripts. There is no real technique.

## Beat 02.1 — First-person car ride

- Camera is in the passenger or driver seat, first person, hands and phone in frame. The campus is still minutes away.
- Look is free (mouse / right stick) inside a constrained car interior. The body does not leave the seat.
- Radio, GPS, and roadside greenery sell the drive. Keep the shot stable; this is not a chase.
- After a short settle (about 8–12 seconds), Jules pulls out a phone. Prompt: **Phone Interact**.

### Acceptance tests

- [ ] First-person look works, and the player cannot clip out of the car or stand up.
- [ ] The phone-up prompt appears only after the settle, and can be deferred a few seconds but not skipped forever (auto-fires at ~25s).
- [ ] No HUD chrome except a faint prompt. The car itself is the UI frame.

## Beat 02.2 — Phone hack and VR sunglasses

- The phone comes up like a **COD Mobile** screen: a virtual stick in the lower left, tap zones on the right, the map and "housing portal" in the center. Mouse/keyboard and a gamepad both emulate that layout. Touch is supported if a device has it.
- Jules is wearing **VR sunglasses**. Toggling them (or confirming on the phone) throws a **holographic UI** into the windshield and cabin: HarborNet Housing, a campus wireframe, and a "deep dive" affordance.
- Jules starts the fictional housing-assignment session from the phone. Flavor is cocky and fast, not technical. No command line, no real URLs, no copy-pasteable attack.
- Confirming the dive, with the sunglasses on, transitions into cyberspace.

### Acceptance tests

- [ ] Phone UI reads as a mobile game overlay (virtual stick + taps), not a desktop terminal.
- [ ] Sunglasses on/off is visible in first person (tint, reflection, hologram authority).
- [ ] The dive cannot start until the sunglasses are on (or are auto-lowered on confirm).
- [ ] No real hostnames, IPs, or exploit steps appear in text or VO.

## Beat 02.3 — Cyberspace flight, satellite route

- Control shifts to a flying / "broom" move over a **satellite view** of the route the car is still driving in the real world.
- The look is **black and phosphor green**, sparse, with glowing roads and building footprints. Students and cars below are blocky, readable silhouettes.
- The player is touring the school before arriving: dorm stacks, the gym mass, the union, the little city of paths between buildings.
- Density should feel like a packed student town — Fable 2 trailer streets, Assassin's Creed rooftops, Hogwarts Legacy grounds — but tinted and unfinished.
- A **color-fill** drives the look: far from the housing server the world is desaturated green; as Jules closes in, color fills back in (`UCHCyberspaceColorFillController`).

### Acceptance tests

- [ ] The flight path is the same road-and-campus route used later in Beat 02.7 (arrival pull-in).
- [ ] ColorFill is ~0 at the far edge and eases toward 1 as distance to the server shrinks.
- [ ] Boost (IA_HackBoost) gives a short dash with a brief cooldown. The player cannot fly off the authored corridor for long; a soft current pulls back.
- [ ] Frame rate holds a playable 30+ on the target 1660 Ti laptop at 1080p Medium, simple lighting.

## Beat 02.4 — Router jump

- Between the dorm buildings a glowing **router** / network bridge spans the gap, stuffed with student traffic.
- Jules dives and **jumps the router**, a scripted hero leap that can take a light player boost. This is the first "parkour in cyberspace" beat, a preview of the later fence.
- After the jump, the digital world **coalesces** around the housing server. ColorFill can be driven with `SetCoalesceOverride` up to 1. The satellite town tightens into a server interior.

### Acceptance tests

- [ ] Missing the optional boost still completes the jump (on-rails fail-forward).
- [ ] The coalesce is a continuous morph, not a hard cut to a new map.
- [ ] The dorm roofs and gym mass remain recognizable so the later real-world arrival rhymes.

## Beat 02.5 — Server minigame

Fast, action-paced, not a typing puzzle.

- A board of **switches** (racks, bus latches, a housing-queue priority, the unlisted frat-house-basement slot, and a few decoy tripwires). `ACHHackMinigameManager` owns state.
- **Timed action prompts** (reroute, pulse, dodge) run between throws so the hands stay busy.
- Timer default: **90 seconds**. Score starts at 0, max 100.
- Mid-run, holographic **housing-form** panels appear: ancestry preset, height, build, and a hobby. These do not pause the timer for long. Choices are packed into `FormChoiceMask` (see Section 03).
- Jules starts to see information that correlates to the search — the unlisted basement, water service, a locker leftover — and then **the visuals drop** (default at 35 seconds remaining). The last intel is audible / haptic / remembered, not readable. The timer keeps running.
- Time expires. The room assignment always succeeds. Only the bonus tier changes.

### Default board (can be remapped in the editor)

| Switch id | Correct? | Points |
|-----------|----------|--------|
| RackA_Port3 | yes | 12 |
| RackA_Port7 | no | 0 (−4 and −2s if thrown) |
| RackB_BusLatch | yes | 14 |
| RackB_Failover | no | 0 |
| HousingQueue_Priority | yes | 16 |
| HousingQueue_Overflow | yes | 10 |
| FratBasement_Unlisted (was GymBasement_Unlisted; frat house basement, C05) | yes | 18 |
| CSSID_Letterhead | yes | 12 |
| Audit_Tripwire | no | 0 |

Action prompts: +8 on a hit, −2 on a miss. Hobby bonuses (Section 03) can nudge timing slightly.

### Acceptance tests

- [ ] A complete run can be finished or can time out; both continue the chapter.
- [ ] Visuals drop once, at the authored remaining-time threshold, and stay down.
- [ ] Wrong switches never soft-lock the board; they cost score and a little time.
- [ ] Form choices persist through the timeout and feed the character seed.
- [ ] The frat-house-basement "unlisted" switch is the diegetic reason the room is assigned.
- [ ] See Beat 02.5b for the CSSID faculty-chief plant.


## Beat 02.5b — Planting the faculty chief (retcon)

This is the story plant Section 11 pays off. It stays entirely inside fictional HarborNet. It is not a real agency hack, not a real credential guide, and not a real document-fraud tutorial. No methods, no real titles, no real letterheads, no steps a player could reuse outside the game.

- Mid-minigame, after the housing form, a second holographic tray slides in: Jules invents a campus-facing identity so the unlisted basement has a **faculty chief** — him. The made-up office is the **Cyber Security Special Infiltration Division** (CSSID), which he flavors, too on-the-nose, as a fake NSA-adjacent subdivision for "agency security and monitoring of America's youth." The name is a joke that sounds official if you say it stuck-up later.
- In-game **HarborNet agents** (toy helpers in the puzzle UI, not a real model and not a real automation handbook) take his prompts and spit out flavor props: a cheesy official picture, a one-page welcome script, a cartoon letterhead. The player picks prompts off a card list and sees stickers / papers appear. That is the whole verb.
- A correct board switch, `CSSID_Letterhead`, scores points and dresses the props. Even if the switch is missed or the timer dies, the **story flag still plants** (`bPlantedFacultyChiefCredentials`). Chapter 11 must be able to fire.
- When the visuals drop, some of this paperwork is among the intel Jules no longer can read. He is cocky and unfinished, which is why hearing Cassian recite the title later lands.

### Acceptance tests

- [ ] The CSSID / faculty-chief plant is clearly a HarborNet puzzle outcome, with no real host, no real agency, and no usable method text in UI or VO.
- [ ] Agent "pictures and scripts" are obviously in-game flavor props (stickers, a portrait frame, a joke memo), not realistic forgeries.
- [ ] `bPlantedFacultyChiefCredentials` is true after any finished or timed-out run.
- [ ] The `CSSID_Letterhead` switch is optional for score, not a soft-lock.

## Beat 02.6 — Hack-score bonus tiers

Resolved by `ACHHackMinigameManager::ResolveBonusTier`. The room is already Jules's either way.

| Score | Tier | What Jules gets |
|------:|------|-----------------|
| 0–39 | None | Shower stays off on night 1. No lockbox extras. More cleanup in the basement. |
| 40–59 | ShowerNightOne | After Section 11, Jules notices the water is off: "Wait, why's the water off, let me just…" A short cutscene plays; we assume the water is on. Shower works night 1. |
| 60–74 | Magazine | Shower night 1, plus a lockbox in the storage nook with a magazine. |
| 75–89 | GeckoEgg | Shower night 1, plus a lockbox with a gecko egg that can be hatched later. |
| 90–100 | PetGecko | Shower night 1, plus a pet gecko already in the place. |

The water cutscene plays on any tier above None, the first time Jules, as owner, enters the utility alcove or bathroom after Section 11. It does not play if the score was under 40; instead the shower is a cleanup task for night 2.

### Acceptance tests

- [ ] Each threshold maps to the correct tier in a dry run of the manager (score 39, 40, 60, 75, 90).
- [ ] The water line and cutscene fire only when `DoesShowerWorkOnNightOne()` is true.
- [ ] Gecko egg is an inventory / world item, not a hatched pet. Pet gecko is already present and can be interacted with as a critter, not a combat pet.
- [ ] Magazine is flavor / collectible, not a stat dump.

## Beat 02.7 — Arrival pull-in

- Cut back to the real car. Color is full. The camera is still first person, then begins to loosen for Section 04.
- The car is **pulling down the path just flown**, now in daylight and real materials: the same dorm stacks, the same router-gap as a service alley, the gym at the end.
- No loading sting if we can help it. This is the rhyme that makes the prologue worth doing.

### Acceptance tests

- [ ] A side-by-side or ghost overlay in an editor preview shows the cyberspace path and the real road sharing the same spline.
- [ ] The gym and dorm cluster are recognizable from the flight.
- [ ] Control remains in the car until Section 04's exit cinematic takes over. The player does not pop into a standing pawn on the asphalt.
