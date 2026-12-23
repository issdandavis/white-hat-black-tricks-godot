# data/tuning/

Tuning packs read by `scripts/tuning_db.gd` (`TuningDB.get_val("<mechanic>.<key>", default)`).
**Empty on purpose:** with no `<mechanic>.json` here the game uses today's numbers exactly.
Only Gamer Grok copies a pack in (from `arcade_lab/exports/...`), after the promotion gate (spec 3.7), then re-runs
controls_regression, sword_input_check, the Day 1 / Day 2 replays and the relevant bridge play script.
Example (`dive_melee.json`): `{"format": "tuning-pack/1", "mechanic": "dive_melee", "values": {"parry_window_mid": {"value": 0.22, "default": 0.22}}}`
Keys: parry_window_low / parry_window_mid / parry_window_high, dodge_cooldown_low, input_buffer, heavy_hold.
