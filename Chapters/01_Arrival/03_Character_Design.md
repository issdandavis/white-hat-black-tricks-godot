# Chapter 1 / Section 03 — Character Design (Seeded)

There is no standalone character-creator menu in Chapter 1. Jules is designed by a **seed** of choices made on the holographic housing form during the server minigame (Section 02.5). The face is withheld until it will land: a first good look as Jules steps out of the car (Section 04), and a hero shot when Ski steals the hat (Section 05).

## What is seeded

| Factor | Source in the minigame | Range | Gameplay effect |
|--------|------------------------|-------|-----------------|
| Ancestry / appearance preset | Housing-form "ID photo" row, 6 presets A–F | `ECHAncestryPreset` | Visual only. No stat change. |
| Height | A slider or two or three height chips on the form | 150–205 cm, authored around 175 cm | Uniform mesh scale = HeightCm / 175. Camera height and some vault cues follow it. |
| Build | Slim / Average / Heavy | `ECHBodyBuild` | Body morph only in Chapter 1. Later combat may use a small stamina or heft difference; keep it bounded. |
| Hobby | One of three: darts, chess, video games | `ECHHobby` | A small bonus and a different time table on campus (below). |

`UCHCharacterSeedGenerator::GenerateFromMinigame` packs these from `FCHMinigameResult.FormChoiceMask`:

- bits 0–2: ancestry (0..5)
- bits 3–4: build (0 slim, 1 average, 2 heavy)
- bits 5–6: hobby (0 darts, 1 chess, 2 video games)
- bits 7–14: height offset from 150 cm (0..55)

The same form always produces the same face (`SourceHash` is recorded so art can be deterministic).

If the player ignores the form, a default seed is used: Preset A, 175 cm, Average, Video Games. The chapter still plays.

## Hobbies — time tables and bounded bonuses

All three are games. They cost different kinds of time and skill, which is the point.

| Hobby | Time table on campus | Skill bound | Small bonus |
|-------|----------------------|-------------|-------------|
| **Darts** | Short evening sessions at the union rec room. Fine aim, short bursts, a little social. | Throw timing, short focus | `ThrowTiming` 1.08× — slightly tighter windows on switch-toss and similar prompts. |
| **Chess** | Longer sit-down blocks during campus club hours. Pattern memory and planning. | Reading a board, patience | `ThinkWindow` 1.15× — a short extra think window on puzzle beats; one valid switch can highlight. |
| **Video games** | Flexible late-night sessions at a dorm or lab PC. Twitch and UI literacy. | Reaction, virtual movement | `FlightHandling` / `TutorialSkip` 1.08× — snappier cyberspace flight, shorter tutorial prompts. |

Bonuses are scalars, not new powers. They must not replace learning the verb.

## When the face is shown

1. **Section 04, car exit.** The cinematic is the first time we really see Jules: a Final Fantasy-quality step onto the curb, reflection in a window or the phone screen, then the Watch Dogs-style walk. The seeded body and face are already in the mesh.
2. **Section 05, hat steal.** The camera comes around to Jules's face as the hat comes off. This is the hero shot — reaction, not a creator preview.
3. The basement reveal (Section 06) can catch Jules in a cracked mirror or a phone selfie, reinforcing the seed without a third "debut."

Do not show a nameless mannequin in the car prologue if we can help it. First person hides the face until it is time; the seeded body can still be visible in a rearview or a windshield reflection if it does not spoil the debut.

## Acceptance tests

- [ ] Two dry runs with the same `FormChoiceMask` produce the same `FCHCharacterSeed` (ancestry, height, build, hobby).
- [ ] Height 150 and 205 both fit doorways and the car exit without clipping.
- [ ] Each hobby's bonus scalar is applied only to its documented channel, and is ≤ 1.15×.
- [ ] Skipping the form still generates a valid default seed and does not stall the minigame.
- [ ] The hat-steal camera uses the seeded face, not a generic head.
