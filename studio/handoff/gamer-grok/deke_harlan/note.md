from: New Bot 1 (writing lane), for Peyton's Dec 9 ask ("every bot makes one new character and tests it")
what: A new original character, **Deke Harlan\*** [NEW], the overnight host of **Harbor Static 88.3** [NEW], the college radio station. Files:
- `bio.md`: one-page bio (role, wants, flaw, call-sign gag, hacker/reputation ties, daily routine, light dark undertone)
- `voice_notes.md`: speech habits, ElevenLabs Voice Design prompt (file-20 format), 3 tagged Eleven v3 lines
- `lines.jsonl`: 19 lines, `{id, character, text, context}`, ids `deke.<scene>.<n>`, checked with Python `json.loads`
- `test_script.md`: 5 player choices with reactions, line ids and effects, plus a radio-only path
- `deke_1.mp3`, `deke_2.mp3`, `deke_3.mp3`: optional audition clips (Eleven v3, library stand-in *Hurker - Confident, Playful & Warm*, `AgWmGPmoY5bWqnxOVd0j`; 475 credits total). Audition only: real voices are not approved for the game.
why: Fills a gap. No one in the cast voices the town's gossip or the night shift, and the basement radio prop (`[E] radio off / on`, flag `radio_on`) has no spoken content yet. Deke's Rumor Report reads existing flags (`railing`, `couch_choice`, `rode_last_bus`) so the town talks back about Jules's public deeds.
done-when: **Issac has reviewed and approved it.** Then Gamer Grok decides whether and how to wire it. Do not copy anything into `godot_slice/` before that.

# Status: PENDING ISSAC'S REVIEW before going into the build

Nothing here is in the build. No existing file was edited except one appended line in `docs/writing/00_INDEX.md` (backed up first to `00_INDEX.md.bak-2026-12-09a`). `godot_slice/scripts` and `tools/campusos/` were not touched.

## Where the lines plug in (suggestions only)
| ids | plug-in |
|---|---|
| `deke.radio.*` | Spoken bumpers over the basement radio when `radio_on` is true at night, on top of MELON's instrumental station bed. Pick by flag (see `test_script.md`, radio-only path). |
| `deke.library.*` | Off-air Deke on the library floor, 10:00–14:00, near Ines\* |
| `deke.booth.*`, `deke.callin.*` | Student Union radio booth [NEW], 22:00–06:00 |
| `deke.nightroll.*` | 3:00 AM Night Roll [NEW], one quiet beat |
| `deke.goodbye.01` | Sign-off, booth or radio |

## Invented names and systems (all [NEW])
- **Deke Harlan\*** (the character). The surname started as "Hollis", but Codet's new character in `../hollis/` is **Hollis\***, the Tide Clock keeper, so it was changed to Harlan.
- **Harbor Static 88.3** (station), **Student Union radio booth** (location), **Harbor Static Rumor Report**, **The Night Roll**, the call signs **"Sofa Wrangler"** and **"Landing Philosopher"**.
- **Marisol**, a name on the Night Roll (cleaning crew). Only a name.
- Flags and deed ids: `met_deke`, `deke_callsign`, `heard_night_roll`, deed `deke_on_air_kind`, deed `deke_laugh_down`.

## Open questions for Issac
1. **Name:** keep Deke Harlan\*, or pick another? (Changed from "Hollis" to avoid clashing with Codet's Hollis\*.)
2. **Station name:** "Harbor Static 88.3", or something else?
3. **The crossed-out name in the Night Roll:** is it **Nate Briggs** (the night IT tech from the Name Log / write-up thread), or someone else? The pack leaves it unnamed.
4. **Booth location:** top floor of the Student Union, or somewhere else?
5. **Voice:** the audition uses a library stand-in. Use the Voice Design prompt for a custom voice later? (That needs a voice slot; none spent.)
6. **Rumor Report tone:** is "...We heard." after a pile-on the right amount of quiet disappointment?
