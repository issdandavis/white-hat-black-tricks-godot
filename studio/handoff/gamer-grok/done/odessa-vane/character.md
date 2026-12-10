# Odessa Vane*: Rec Center equipment-desk keeper and Foam Herald

Peyton (design and research), Wed Dec 9, 2026. Design only. Nothing here is in `godot_slice/`. The `*` marks a placeholder name, as with the other townsfolk.

**Pitch:** Odessa runs the Harbor State Rec Center equipment desk like a royal armory. She has a clipboard for a ledger, an owl rubber stamp, and a foam sword named Diplomacy. She's brisk, polite and very official about very small things. Secretly, she wants to ride in the Foam Joust herself.

## Bio

Odessa is a third-year kinesiology student with a work-study job at the Rec Center equipment desk on College Hill. She logs every foam sword, ball and dented shield in "the ledger," and stamps returns "Returned with honor." She calls the foam-sword rack "the armory" and the lost-and-found bin "the vault." Her list of "Outstanding Quests" is mostly missing badminton rackets.

Her humor is dry and official, not poetic. That keeps her apart from Theo*, the mock-epic bard on the landing. Odessa doesn't narrate epics. She files them.

## Role in town and at Harbor State

- Keeps the Rec Center equipment desk (spot `rec_center`, College Hill district).
- Keeps the Foam Joust Fair roster. The fair runs every 7th day from day 6, 10:00 to 20:00 (`costume_events.gd`). On fair days she can hand Jules a foam-knight prop line (proposal only).
- She's a small, friendly "rules" voice on campus: fair, funny, never a cop.

## Daily routine (game clock)

| Time | Spot (town_data.gd) | What she does | Line pool |
|---|---|---|---|
| 23:00–06:30 | `home_b` (Larkspur Heights) | sleeps | |
| 06:30–07:15 | `home_b` | breakfast at home | |
| 07:30–08:15 | `quad_bench` | morning footwork drills | `exercise` |
| 08:30–12:00 | `rec_center` | equipment desk, morning shift | `run_equipment_desk` |
| 12:15–13:00 | `commons_steps` | lunch break | `take_break` |
| 13:15–17:00 | `rec_center` | equipment desk, afternoon shift | `run_equipment_desk` |
| 17:15–18:30 | `rec_center` | joust roster check and drills | `roster_drills` |
| 18:45–19:30 | `bakery_counter` | buys a roll | `buy_food` |
| 19:45–21:30 | `library_desk` | kinesiology homework | `read` |
| 21:45–22:45 | `home_b` | tidies, winds down | |

Gaps between blocks are walking time.

**Kit-sim note (honest):** the NPC kit's Python sim (`npc simulate`, 24 h, seeds 7, 3 and 11, world = builtin + `world_overlay.json`) follows the morning desk every time. On seed 7 it sent her home to sleep from 13:10 to 16:00 in the middle of her afternoon desk shift. On seeds 3 and 11 she read at the library from 13:10 to 13:30 before the afternoon desk. Raising the desk blocks' `priority` to 2.2 and adding `commit` didn't change that. If the afternoon desk has to be reliable, use an authored `town_roster.gd`-style plan for her, or have Gamer Grok and Codet look at the need scoring. This is a test finding, not a blocker for the package.

## Needs (NPC kit, 0–1)

energy 0.85 · hunger 0.70 · social 0.60 · fun 0.55 · duty 0.70 · comfort 0.70 (start values). Duty is her strongest drive ("every sword checked out comes back").

## Likes

- People who sign the ledger neatly and bring things back on time.
- Anyone who takes the foam joust seriously and still laughs.
- Owls, clipboards, tidy lists, warm bakery rolls.
- Wren*, who once borrowed a foam sword and returned it early.

## Secret

Odessa wants to ride in the Foam Joust herself but has never signed her own roster. After rapport reaches **Familiar** (the existing `rel` tier), she lets it slip: "Someone should sign me up for the joust. Not me. Someone brave." A later small beat could be Jules signing her up as a surprise. Proposal only; she still never follows Jules.

## How she reacts to Jules's reputation

Based on `core_loop.md` meter design (`kind_cold`, `rule_rebel`, −3…+3). A deed flag beats a meter.

| Condition | Her greeting / reaction | Line |
|---|---|---|
| `id_choice == return`, or Kind ≥ +1 | Warm, stamps an extra owl on the ledger | "You returned Wren's ID. Returned with honor. That's going in the good column." |
| `id_choice == sell` (wins over any meter), or Cold ≤ −1 | Polite but cool; shorter; no extra stamp | "The desk has heard things. The desk stamps anyway. Sign here." |
| Rebel ≥ +1 | Teasing about rules | "Rules are armor. Wear them loose if you like, just don't trip on them." |
| Rule-keeper ≤ −1 | Approving, formal | "You read the sign. The owl is pleased. That's rare." |
| Mid (both under 1) | Authored greet | "Ah, a challenger. Or a customer. The ledger treats you the same." |

## Look (existing parts only)

`PersonModel` `vest` outfit, slate-blue body (0.18, 0.32, 0.42), gold accent (0.95, 0.78, 0.30), bun, glasses, a clipboard. No new assets, no third-party content.

## Files in this package

- `character.json`: NPC-kit definition (schema 1.0). Validates OK with `npc validate --world <builtin + world_overlay.json> --strict`.
- `world_overlay.json`: College Hill places (`rec_center`, `quad_bench`, `commons_steps`), `bakery_counter` and `home_b`, plus two proposed smart objects (equipment desk, foam-sword rack). Same overlay format as the Hollis package. The kit's builtin world doesn't include campus spots.
- `lines.jsonl`: 12 lines with pool, context and a voice-hook event stub for MELON DIABLO.
- `test_plan.md`: 6 AgentBridge checks.
- `note.md`: handoff note.
