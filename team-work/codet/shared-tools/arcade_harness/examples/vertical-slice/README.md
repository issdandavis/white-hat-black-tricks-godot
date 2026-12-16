# Vertical slice (Wed Dec 9, 2026 PT, seed 7, 500 episodes/bot)

| Folder | Sim | Verdict |
|---|---|---|
| `builtin-reference/` | builtin `parry_pulse_ref` (our own Python reference sim + renderer), plus a live Grok rubric and a stdio parity check | PASS (exit 0); P4 pending |
| `arcade-lab-godot/` | Gamer Grok's real Godot `parry_pulse` cabinet over `--arcade-bridge`; frames rendered by Godot (xvfb), plus a live Grok rubric | P1 FAIL (HUMAN-ISH 84% > 80%), exit 1 |
| `arcade-lab-godot-window-0.19/` | same, `--tuning parry_window_s=0.19` (the sweep's suggestion) | PASS (HUMAN-ISH 67.4%), exit 0; P5 candidate |
