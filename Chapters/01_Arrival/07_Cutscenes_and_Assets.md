# Chapter 1 / Section 07 — Cutscenes, Assets, and Test Index

## Cutscene list

All sequences are Level Sequences (or a cinematic rig plus a Sequence). Names are suggested asset names under `Content/Cinematics/Chapter01/`.

| ID | Sequence | Section | Notes |
|----|----------|---------|-------|
| CS_01_CarSettle | Car interior settle, first person | 02.1 | No face yet |
| CS_01_PhoneUp | Phone comes up, sunglasses hologram | 02.2 | Hands + HUD |
| CS_01_EnterCyberspace | Dive from the windshield into the satellite world | 02.2–02.3 | Continuous, not a load |
| CS_01_RouterJump | Hero leap over the dorm-gap router | 02.4 | Fail-forward if boost is missed |
| CS_01_ServerCoalesce | Digital town tightens into the server | 02.4–02.5 | ColorFill override |
| CS_01_VisualsDrop | Housing intel cuts out mid-minigame | 02.5 | Gameplay stays live |
| CS_01_ArrivalPullIn | Real car on the flown path | 02.7 | Rhyme with 02.3 |
| CS_01_CarExit | Final Fantasy-quality get-out-of-the-car | 04.1–04.2 | Blends into gameplay, no black frame |
| CS_01_CSSIDPlant | In-game agents make pictures and scripts for the fake letterhead | 02.5b | Flavor props only, no real method |
| CS_01_WaterOff | "Wait, why's the water off, let me just…" | 06.1 / after 11 | Only if shower bonus |
| CS_01_DumpReveal | First look at the basement as a dump *and* a ring | 10.1 | Drop-in from the coal chute |
| CS_01_FratNotice | Housing hook: start a frat to keep it | 06.3 / after 11 | RA or HarborNet message |
| CS_01_HatStealFace | Ski takes the hat, camera on Jules's face | 05.3 | Seeded hero shot |
| CS_01_FenceRunFP | Sees it, runs, first-person fence approach | 05.4 | Hands off to the QTE |
| CS_01_BoardKick | Landing kick, board to Jules's side, hat back | 05.5–05.6 | Branch if B was missed |
| CS_01_SkiRecruit | Optional tour-guide offer | 05.6 | Can also play as in-game talk |
| CS_01_OtherBoard | "I have another board" | 08.1 | Handoff into the tour |
| CS_01_CampusTour | Authored campus tour on boards or foot | 08.2 | Ends on the pointing shot |
| CS_01_DormPoint | Ski points out the frat house basement | 08.3 | Side-yard door locked; coal chute readable |
| CS_01_SideYardBrawlEnd (was CS_01_RoofBrawlEnd; coal chute side yard, C05) | Coal chute opens after the smokers are cleared | 09.3 | Winnable fight, not the scripted loss |
| CS_01_AmariTakesClub | Amari tactically beats Holland and becomes leader | 10.2 | Smart, not a brute-cut |
| CS_01_GauntletLoss | Scripted knockdown at the end of wave 4 | 10.3 | Unwinnable on purpose |
| CS_01_CharterShutdown | Cassian announces the unused dorm, the chief, and CSSID | 11.1 | Stuck-up tone |
| CS_01_WellActually | Jules steps out of the shadows: "Well, actually…" | 11.2 | Seeded face, short line |
| CS_01_EnemyOfEnemy | Amari and Holland start two-sided friendships with Jules | 11.3 | Uneasy, not instant loyalty |
| CS_01_WrenReveal | Wren Calder reveals themself as the true villain | 11.4 | Quiet, after Jules's reveal |

## Asset list (free-leaning Fab / Megascans / Quixel)

Prefer **Fab** free and **Megascans / Quixel** assets that ship with an Epic / Fab account, plus Unreal Engine starter and engine content. Do not drop in paid Marketplace packs unless Issac already owns them. Check each asset's Fab license before shipping a build.

### Blockout and architecture

- Engine **Basic / Open World** templates and **Modeling Mode** boxes for the 22 × 16 m basement greybox.
- Megascans concrete, painted brick, cinder block, scuffed linoleum, terracotta or vinyl floor tiles.
- Megascans pipes, conduit, duct, rusted steel, ceiling tiles, insulation.
- A simple metal stair or industrial stair Megascans / Fab kit for the alley entrance.
- Gym-adjacent exterior: painted cinder, loading-door metal, asphalt, curb, chain-link and a pipe-rail fence (the hat-chase fence).
- Frat house side yard: fence, wet lawn and gravel (Megascans), a 1.2 m old coal chute door, a dumpster or pipe for the authored route.

### Dorm dress

- Worn mattress, moving boxes, milk crates, a stained sofa or two lounge chairs, a crooked floor lamp.
- Cardboard, trash bags, graffiti decals, faded paper banners (custom decals for fake frat letters — do not use real Greek-org marks).
- A metal lockbox or footlocker (bonus magazine / egg).
- A basic bathroom kit: stall, shower tray, sink, utility sink, breaker panel.
- Kitchenette: cheap cabinets, a sink, a mini-fridge if a free one exists; otherwise a greybox fridge.

### Characters, props, and critters

- A stylized base body that can take the six ancestry presets, height scale, and three builds. Start with a Marketplace / Fab stylized character only if the license is free for this use; otherwise a mannequin plus a later custom mesh.
- A college cap (the hat), a skateboard, and a spare board for the kick.
- A small gecko (or a simple stylized reptile) and a gecko-egg prop.
- A magazine prop (original cover art; do not pack real magazine covers).
- Jules's phone and VR sunglasses (hero props, likely custom).
- Ski: stylized first-year outfit, board, no child mesh, plus a spare scruffy board.
- Amari and Holland: distinct stylized college fighters (Amari sharper and more composed; Holland heavier and proud).
- Harbor Charter pack and Cassian: pressed, stuck-up silhouettes, no scruff.
- Wren Calder: quieter costume, readable at a glance as not part of the stuck-up chorus.
- Side-yard smokers: 3–4 scruffy gang regulars, cigarettes or a prop equivalent, no child meshes.
- Fight-club ring dress: crate seats, a chalk or tape ring, a beat-up leader chair, hanging work lights.
- Flavor CSSID props: an obviously fake in-game letterhead, a cheesy portrait frame, a one-page memo — original art only.

### Vehicles, cafe, campus

- A simple compact car interior (first-person) and exterior for the curb shot. Fab vehicle interiors, or a custom greybox interior for the prologue.
- Cafe counter, cups, stools, a menu board with original Harbor State art.
- Campus set dressing: benches, bikes, planters, notice boards, quad lawn (Megascans grass / dirt / concrete pavers). Keep density up so the "little city" read holds.

### VFX, UI, and audio

- Niagara: phosphor trails, hologram scanlines, a data-dust coalesce, a small kick-spark on the board.
- A Material Parameter Collection `MPC_Cyberspace` with `ColorFill` and `PhosphorTint`.
- UMG: COD Mobile-style phone overlay, holographic housing form, QTE prompts (X / Y / B), a small chapter lower-third.
- SFX: car cabin, phone taps, a stylized "dive," switch throws, a fence rattle, a board kick, cafe murmur, frat-party-above muffled thumps.

### Input assets to create in `Content/Input/`

Listed in `Config/DefaultInput.ini`: `IMC_OnFoot`, `IMC_CarRide`, `IMC_PhoneHack`, `IMC_Cyberspace`, `IMC_ServerMinigame`, `IMC_QTE`, plus `IA_Move`, `IA_Look`, `IA_PhoneInteract`, `IA_Confirm`, `IA_Cancel`, `IA_HackPrimary`, `IA_HackSecondary`, `IA_HackBoost`, `IA_ToggleSunglasses`, `IA_QTE_X`, `IA_QTE_Y`, `IA_QTE_B`.

### Maps to create in `Content/Maps/`

| Map | Use |
|-----|-----|
| `L_Prologue` | Car + cyberspace + server (can be sublevels) |
| `L_HarborBlock` | Arrival curb, Cafe Row cafe, quad, fence alley, gym exterior, frat house exterior and side yard |
| `L_FratBasement` (was `L_GymBasement`; frat house basement, C05) | 22 × 16 m greybox, can be a sublevel of `L_HarborBlock` |

Point `GameDefaultMap` / `EditorStartupMap` at these in `Config/DefaultEngine.ini` after they exist.

## Acceptance test index

Run these as a Chapter 1 pass once the maps exist. Details live in each section file.

1. Section 01 — hook can be stated; sandbox language is clean; Ski is not a minor.
2. Section 02 — car look, phone + sunglasses, flight path rhyme, color-fill, fail-forward router jump, minigame timeout and visuals drop, all five bonus tiers, arrival pull-in on the same spline.
3. Section 03 — seed is deterministic; height extremes fit; hobby bonuses stay bounded; hat-steal uses the seeded face.
4. Section 04 — no black frame on the car exit; control steals smoothly; seeded body; parkour still gated; NPCs do not follow.
5. Section 05 — Mara stays at the counter; hat-steal arms after the cafe; face shot; fail-forward chase; X / Y / B windows; hat always returns; board matches the B result; Ski tours only when asked.
6. Section 06 — footprint and doorway tests; dump reads large; coal chute is the Chapter 1 entrance; frat hook after the reveal; bonus items match the tier; cleanup can pause.
7. Section 08 — spare board always exists; tour ends on the pointing shot; alley is not the sneak-in.
8. Section 09 — parkour route fail-forward; side-yard fight winnable and retryable; no lethal fall; coal chute opens on a win.
9. Section 10 — Amari wins tactically; waves 1–3 winnable; wave 4 always scripted-loss; Holland and Amari stay for 11.
10. Section 11 — stuck-up Charter speech names CSSID; "Well, actually…" lands; friendships start; Wren is the true-villain beat; CSSID stays fictional.

## C++ stubs that back this chapter

| Class | Role |
|-------|------|
| `ACHPrologueGameMode` | Beat state, input context swaps, bonus query, starts the hat-chase QTE |
| `ACHProloguePlayerController` | Enhanced Input, including X / Y / B |
| `ACHHackMinigameManager` | Timer, switches, score, bonus tier |
| `UCHCharacterSeedGenerator` | Seed from form bits |
| `UCHCyberspaceColorFillController` | Desat green → full color |
| `UCHQTESequenceComponent` | Fence QTE windows |
| `ACHTourGuideNPC` | Ski, recruit, authored tours, no stalking |
| `ACHFightGauntletManager` | Waves 1–3 fair; wave 4 scripted loss |
