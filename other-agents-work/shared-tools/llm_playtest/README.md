# llm_playtest

A cloud LLM plays **White Hat, Black Tricks** through the game's AgentBridge (`wbt-agent/1`) and tells you what broke:
stuck spots, action loops, soft-locks, crashes, odd text, and anything the model itself flags as a bug. Works with
**Grok (xAI)** and any OpenAI-compatible open-source host (Hugging Face router, OpenRouter, Together, Fireworks, Groq,
or your own vLLM/Ollama). Stdlib-only Python 3.9+, MIT, original work. It never edits the game: against the real game it
plays a throw-away **copy** of `godot_slice`.

```
playtest run --provider grok --snapshot --goal try_pc_and_npc --steps 30     # copy godot_slice, run the copy headless, play it
playtest run --provider hf --model Qwen/Qwen3-32B --connect 8765             # a bridge you already started
playtest run --provider mock --fake-bridge                                   # no game, no network (CI / trying the tool)
playtest providers        # which presets exist and whether each key env var is set (never the value)
playtest goals            # built-in goals / personas
```
`/workspace/shared-tools/llm_playtest/playtest` is the launcher (`python3 llm_playtest.py` works too).

## API keys (never printed, logged or put in a report)
| preset | endpoint | env var | default model |
|---|---|---|---|
| `grok` | `https://api.x.ai/v1` | `XAI_API_KEY` | `grok-4-1-fast-non-reasoning` (fast, multimodal; try `grok-4-1-fast-reasoning` or any id from the xAI console with `--model`) |
| `hf` | `https://router.huggingface.co/v1` | `HF_TOKEN` | `meta-llama/Llama-3.3-70B-Instruct` (vision: `Qwen/Qwen2.5-VL-72B-Instruct`; add `:provider` to pin a backend) |
| `openrouter` | `https://openrouter.ai/api/v1` | `OPENROUTER_API_KEY` | `meta-llama/llama-3.3-70b-instruct` |
| `together` | `https://api.together.xyz/v1` | `TOGETHER_API_KEY` | `meta-llama/Llama-3.3-70B-Instruct-Turbo` |
| `fireworks` | `https://api.fireworks.ai/inference/v1` | `FIREWORKS_API_KEY` | `accounts/fireworks/models/llama-v3p3-70b-instruct` |
| `groq` | `https://api.groq.com/openai/v1` | `GROQ_API_KEY` | `llama-3.3-70b-versatile` |
| `local` | `http://127.0.0.1:8000/v1` (`--base-url`) | `LOCAL_LLM_API_KEY` (optional) | none: `--model` required |
| `mock` | offline | none | deterministic scenarios, see below |

The key comes from the environment, `--key-env NAME`, or `--api-key-file PATH`; there is deliberately no `--api-key VALUE`
flag (it would land in shell history). A missing key exits **2** and names only the variable. The key is sent only in the
`Authorization` header, refused over plain `http://` to non-loopback hosts, and scrubbed from every error message. Model ids
change often: if a default is retired, pass `--model` (the presets are starting points, not promises).

## What a run does
1. connect to the bridge (`--connect [HOST:]PORT`, default 127.0.0.1:8765; **loopback only**), `hello` (protocol must be `wbt-agent/1`), `reset {seed,start}` (skip with `--no-reset`), `places`.
2. each turn the model sees the goal/persona, the allowed actions, the places list and a compact observation (clock, place, position, objective, focus, nearby people/objects with verbs, dialogue, menu, events) plus the result of its last action; it answers ONE JSON object:
   `{"action": "go_to", "args": {"target": "objective", "gait": "jog"}, "thought": "...", "observation_note": "...", "bug_flag": null, "done": false}`
3. the reply is **strictly validated** (action allowed, arg types and ranges, ids non-empty). Unusable output (prose, fenced JSON is accepted, truncated JSON, bad args) triggers one **repair re-prompt**; if that fails too, a harmless `observe` is sent and counted as a fallback. Five unusable turns in a row end the run as `llm_unusable`.
4. the action goes to the bridge as one NDJSON line (`go_to`, `interact`, `talk`, `choose`, `wait`, `low`, `board_on/off`, `skate_trick`, `sleep`, `observe`, `places`; `attack/parry/dodge` only via `--actions`). `reset`, `quit`, `profile` and `char` belong to the harness, never the model. Note: the request's `id` field is the **object id** for `interact`/`talk` and is echoed by the bridge, so the tool never sets a request id.
5. detectors run after every step (below); the first sign of a problem is a recoverable **warning** that is also fed back to the model ("you are not making progress..."); only a problem that **persists** `--patience` more steps fails the run and stops it.

### Goals / personas
`explore_room`, `try_pc_and_npc`, `boundary_breaker` (a mischievous QA tester), `first_day` (follow the objective until `obs.done`).
`--goal NAME | path/to/goal.json | "free text of at least 3 words"`. Goal files: `{"id","goal","persona","max_steps","allowed_actions","success":{"obs_done","min_places","min_interactions","min_talks","min_steps"},"tips":[...]}` (`playtest validate-goal FILE`).
When `success` is declared and met the run stops with `goal_met`; otherwise the model ends it with `"done": true` (`goal_met` optional).

### Detectors and exit codes
| finding | trigger (defaults) | severity |
|---|---|---|
| `stuck` | last 6 movement actions (`go_to`, `low` with move) all stayed within 0.5 m (`--stuck-window`, `--stuck-eps`) | critical when it persists, minor if the player recovers |
| `action_loop` | same action+args 4x (8x for `wait`/`observe`) or an A,B / A,B,C cycle 3x, with no change in position / place / dialogue / menu / objective / focus / money (`--loop-repeat`) | major when it persists |
| `error_streak` | 5 failed bridge calls in a row (`busy`/`timeout` = major: the game is not taking input; other refusals = minor) | |
| `bridge_disconnect` / `bridge_timeout` / `bridge_protocol_error` / `bridge_busy` / `reset_failed` / `protocol_mismatch` | the bridge died, hung (`--bridge-timeout`), sent non-JSON, or another client holds it | critical |
| `unexpected_error_code` | a bridge error code outside the known "player mistake" set (`too_far`, `not_in_focus`, `unknown_id`, `busy`, ...) | major |
| `llm_bug` | the model's own `bug_flag` (severity minor/major/critical) | as flagged |
| `llm_unusable`, `llm_error`, `llm_auth_failed` | the model could not produce usable output / the API failed after retries / HTTP 401-403 | major / major / critical |

`--fail-on` (default `major`) sets the lowest severity that fails the run; `--require-goal` also fails when the goal is not completed.
**Exit codes: 0** pass | **1** playtest failure (bugs, stuck, loop, crash, disconnect, unusable model) | **2** bad input, bad goal, missing or rejected API key | **3** environment (no Godot, another Godot running, bridge did not start).
Console ends with one marker line: `PLAYTEST PASS|FAIL steps=N stop=REASON bugs=N failures=N tokens=N wall=Ns report=PATH`.

### Reports (`--out-dir`, default `./playtest-out/<time>/`)
`report.md` (verdict, failures, anomalies, coverage, latency/tokens, model-output quality, full step transcript) and `report.json`
(`llm-playtest-report/1`: same data, plus per-step raw model reply (500 chars), timings, positions). Coverage = places/areas visited, interactables seen/used, people talked to, menus and speakers seen, distance walked, bounds, actions used, bridge errors by code. Latency = mean/p50/p95/max for the model and the bridge; tokens = prompt/completion/total from the provider's usage field.

## Where it plays
| target | flags | notes |
|---|---|---|
| a live bridge | `--connect 8765` | start the game with `godot --path godot_slice --headless --fixed-fps 60 -- --agent-bridge --port 8765 --agent-fast` |
| **snapshot (recommended)** | `--snapshot [--project DIR] [--render] [--keep-snapshot]` | copies the project (minus `logs/`) to a temp dir, runs `godot --import` there, starts Godot with the bridge on a **free port**, plays, sends `quit`, deletes the copy. Refuses to start while another Godot process is running (`--force-busy` overrides). Never touches `godot_slice/`. Same idea as `tests/controls_regression/run_on_snapshot.sh`. |
| fake bridge | `--fake-bridge` | built-in `wbt-agent/1` town (`llmplay/fakebridge.py`): no Godot, instant. For CI and for trying a model's prompt handling. |
| SimAgentBridge | `chartest bridge-serve PKG --port 9000` then `--connect 9000` | the character_harness adapter speaks the same protocol |

### Vision (`--vision`)
Adds screenshots to each turn as OpenAI `image_url` blocks (`data:image/png;base64,...`); history stays text-only to keep tokens down. The bridge only renders frames when it is NOT in `--headless/--agent-fast` mode, so use **`--snapshot --render`** (xvfb + software Vulkan, slower) or a windowed game. The tool asks for `screenshot:true` and `views:[first,...]` (`--views first,third`, 640x360) and reads the PNG paths from `obs.screenshot_path` / `obs.views`. Software rendering compiles shaders on the first frame (about 110 s measured, 4 rendered steps took 186 s in total), so `--bridge-timeout` defaults to 300 s when rendering. Frames land in the game's `user://agent_shots/` (the bridge's own folder), not in the snapshot. Fallback hook: `--capture-cmd "scrot {out}"`. With no frames the run continues text-only and the report says so (`no_frames`, frames_missing). Use a vision-capable model (the `grok` default, or `--model Qwen/Qwen2.5-VL-72B-Instruct` on `hf`/`openrouter`...; the preset picks its vision model when `--vision` is set and you gave no `--model`).

## Mock backend (offline, deterministic)
`--provider mock --mock-scenario explore|stuck|loop|malformed|malformed-hard|bug|llm-error|done-early|plan` (`--mock-plan FILE`: a JSON list of decisions or raw strings, replayed in order). `explore` is a simple heuristic player (answers menus, follows the objective if the goal mentions it, talks to people, uses objects, visits places) good for smoke-testing the bridge and the detectors.

## Cost and speed tips (Issac: "use Grok if the others take time")
Default `grok` model is non-reasoning and fast (~1 s per turn). Each turn sends the system prompt + the last 6 turns of text + one compact observation (~700-1500 tokens). `--steps` caps turns, `--budget-tokens N` stops at N total tokens, `--max-wall S` caps seconds, `--timeout S` per request, `--max-retries 3` (429/5xx/network, exponential backoff, honours `Retry-After`). Run several models on the same `--seed`/`--goal` and compare `report.json`.

## Tests
```bash
python3 -m pytest -q -p no:cacheprovider        # also run by /workspace/shared-tools/run_all_tests.sh
```
Real sockets throughout: a fake OpenAI HTTP server for the client and CLI, a fake `wbt-agent/1` TCP server for framing, disconnects, hangs, garbage, `busy`; a fake Godot binary for the snapshot launcher; SimAgentBridge parity when `character_harness` is present. No test needs a network, an API key or Godot.

## Files
`llm_playtest.py` / `playtest` (entry) | `llmplay/{providers,client,bridge,frames,actions,prompts,detectors,loop,report,mock,fakebridge,game,cli}.py` | `goals/*.json` | `examples/` (a real run against the game's bridge) | `LICENSE` (MIT)
