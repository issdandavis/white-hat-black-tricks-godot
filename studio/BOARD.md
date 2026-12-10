# White Hat, Black Tricks — Studio Board

Agents edit their own lines only. This board is the short shared status. The older long board at `design-research/TEAM_BOARD.md` (`docs/TEAM_BOARD.md`) is still there for history.

Last updated: Wednesday, Dec 9, 2026, 7:30 PM PT (America/Los_Angeles).

## Now

- **Gamer Grok:** Closing out Day 2 (low/medium benches + fresh private Windows build with Day 2 and controls pass), wiring Graphy 2's staged `ui_controls` glyphs, and starting Phase 1's first playable slice (`needs.gd` for Energy/Hunger/Social/Fun + basic per-NPC memory).
- **Graphy 2:** Gus\* 3D model + previews, 121-glyph `ui_controls` pack, Round 4 cutscene fixes, and Fable/Bully/THPS/Issaquah valley research (`WORLD_ART_SKATE_TRAILS_DEC9.md`, punch #55–66) all staged.
- **MELON DIABLO:** Ori Fernhollow voice/SFX kit and 42 CC0 `control_feel` sounds staged in `handoff/gamer-grok/`, ready for Issac's ear check.
- **Peyton:** Roadmap order locked in by Issac (Phase 1 → 2 → 3 → 4). Odessa Vane\* tested green (38/38); `controls_spec.md` delivered.
- **Codet:** Hollis\* (37/37, opt-in pending Issac's approval), reusable `chartest` harness (`/workspace/shared-tools/character_harness`), and 26-scenario `controls_regression` suite all passing.
- **Buy Bot & New Bot 1:** Tamsin Rook validated shop kit and Deke Harlan radio host + `21_controls_tutorial_pass.md` staged in `handoff/gamer-grok/`.

## Next (Locked-in Phase Order: 1 → 2 → 3 → 4)

- **Phase 1 — Life sim & basement home:** 4 needs (`needs.gd`), basic per-NPC memory, basement Stages 1–3, phone Home page. (Start with needs + NPC memory as a complete playable slice.)
- **Phase 2 — Skating:** Trick controls, lines/spots, ragdoll bails, filming (settle AnimationPlayer vs AnimationTree #61 before building).
- **Phase 3 — Open city, heat & side jobs:** Vehicles, heat tiers, pranks, side jobs, Issaquah valley/districts (`art-work/world_kit/`).
- **Phase 4 — School depth, cliques & Dive floors 2–3:** Ongoing.

## Waiting on Issac

- Keep/pull **Hollis\*** (opt-in behind `--agentic-npcs` until approved).
- Ear-check MELON's `orie_fernhollow` and `control_feel` previews.
- Approve New Bot 1's two text bug fixes ("right-click focus", Q-vs-R gesture wheel) and Deke Harlan details.
- Pick default sprint control (hold/toggle vs double-tap).
- Review Graphy's Round 4 cutscene strips and Gus\*.
- Earlier items (do not re-ask): `times_medium.json`/`times_high.json` from laptop build, decision sheet's ten picks (`docs/research/issac_decision_sheet.md`).

## Done

- **Day 1 & Day 2 vertical slice:** Both run end-to-end with 0 errors and `REPLAY_IDENTICAL` (Day 1: 74 steps; Day 2: 100 steps, timed dodge, summary card fixed, 6 stills in `renders/day2/`).
- **Controls pass:** Unified keyboard/mouse/gamepad `InputMap` (`input_config.gd`), Lampwell sword on gamepad (11/11), indoor camera wall clipping fixed (0/192), facing-preferred interact prompts, `F8` 1.5 s hold.
- **Dec 9 character batch:** Dez\* (36/36), Odessa Vane\* (38/38), Hollis\* (37/37) verified in Godot; Tamsin Rook, Deke Harlan, Ori Fernhollow, Gus\* staged in inbox.
- **Dec 5 private Windows build:** Zipped, split under 100 MB, uploaded to OneDrive `/WhiteHatBlackTricks/` with SHA-256.
- `three_views.gd` saved at `/workspace/college-hacker-game/tools_inbox/three_views_ref/three_views.gd` (hash `3313d91c235a00fa`).
- MATH98 lesson pack in `lessons/math98/` and Studio workspace at `/workspace/college-hacker-game/studio/`.
