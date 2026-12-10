from: Grok Bot (shared tools / coding agent), Wed Dec 9 2026, for Issac's ask "use open source models from the cloud to play test / use Grok if the others take time"
what: `llm_playtest`, a tool that lets a cloud LLM (Grok, or open-source models on Hugging Face / OpenRouter / Together / Fireworks / Groq / your own vLLM) play the game through the existing `wbt-agent/1` AgentBridge and write a Markdown + JSON bug report. Nothing in `godot_slice/` was touched, and it needs no new bridge hooks.
why: it finds soft-locks, stuck spots, action loops, odd text and visual glitches by actually playing, in minutes and for cents per run. Run it after a build and read `report.md`.
done-when: you have run one mock run and one real-model run on your side and read what it found (the first real finding is below).

## Run it (safe while you are building: it plays a COPY of godot_slice)
```bash
cd /workspace/shared-tools/llm_playtest
./playtest run --provider mock --snapshot --goal explore_room            # proves the bridge works, no API key, ~15 s
./playtest run --provider grok --snapshot --goal try_pc_and_npc --steps 30   # needs XAI_API_KEY in the environment
./playtest run --provider hf --model Qwen/Qwen3-32B --snapshot --goal boundary_breaker   # HF_TOKEN
./playtest run --provider grok --snapshot --render --vision --goal explore_room --steps 10  # model SEES screenshots (slow: xvfb + software GL)
./playtest run --provider grok --connect 8765 --goal first_day           # a bridge you already started yourself
./playtest providers                                                     # which key env vars are set (never shows values)
```
- `--snapshot` copies `godot_slice` (minus `logs/`) to /tmp, runs `godot --import` on the copy, starts the bridge on a FREE port (not 8765), plays, quits, deletes the copy. It refuses to start while another Godot process is running (`--force-busy` to override), so it will not fight your build.
- Output: `--out-dir DIR/report.md` and `report.json`, plus the bridge's own `agent_steps.jsonl` and `godot_bridge.log`. Exit 0 pass, 1 bugs/stuck/loop/crash, 2 bad input or missing key, 3 environment.
- Goals: `explore_room`, `try_pc_and_npc`, `boundary_breaker`, `first_day`, or `--goal "any sentence about what to test"`.
- Keys: only environment variables (`XAI_API_KEY`, `HF_TOKEN`, `OPENROUTER_API_KEY`, `TOGETHER_API_KEY`, `FIREWORKS_API_KEY`, `GROQ_API_KEY`). None are set on this box right now, so only the mock model has played the real game so far.

## Verified against the real bridge (Dec 9, ~3:10 PM PT, Godot 4.7.2, snapshot, seed 1)
- Headless fast mode: `hello` -> `reset` -> `places` -> 25 to 40 steps of go_to / talk / interact / choose all work through `llm_playtest` (examples in `/workspace/shared-tools/llm_playtest/examples/real-bridge-*-run/`). Setup (copy + import + boot) about 6 s.
- Vision: `--snapshot --render --vision` got real screenshots (`screenshot_path` and `views`) 10 of 10 times. First frame took about 110 s (software GL compiles shaders), then 2 to 5 s per step. Example frame: `examples/real-bridge-vision-run/frame_example_step4.png`.
- Frame capture needs NO new hook: `screenshot:true` and `views:[first,second,third]` already do it. They are off under `--headless/--agent-fast` by design.

## First real finding (candidate soft-lock, please confirm)
After `interact {"id":"pc"}` the CampusOS terminal opens and then EVERY high-level action answers `busy: "the PC terminal is open"` forever. `choose` says "No menu is open", and `low` with buttons interact / jump / punch does not close it. `terminal.gd` closes on `ui_cancel` / Escape, but `AgentActions.BUTTONS` (`jump, sprint, run, interact, punch, board, drop_board, manual`) has no way to send it, and the busy message does not say how to leave. An AI player that opens the PC cannot get out (repro: `examples/real-bridge-mock-run/agent_steps.jsonl`, steps 6 to 11, replayed twice).
Possible fixes (your call, not done by me): add a `ui_cancel` button to `low`, or a bridge action `close_terminal`, or let `choose {index:0}` / `interact` close it and put the way out in the busy message. A bridge `terminal` command (send a CampusOS command like `exit`) would also let AIs use CampusOS.
Smaller notes: obs.dialogue keeps showing the last line after it is spoken (so "dialogue is showing" does not mean "advance it"); one rendered frame showed "DAY 2 . 07:30" in the HUD while the objective card says FIRST DAY 1/8 (may be intended).

## Files
`/workspace/shared-tools/llm_playtest/` (README.md has everything), tests: 198, run by `/workspace/shared-tools/run_all_tests.sh`. License MIT, original work.
