# ChoiceScript logic tests for White Hat, Black Tricks

This folder tests the **rules** of the game (who is where, when the bus leaves, when the PC tool unlocks, who gets punched) by
generating lots of small made-up stories and playing them thousands of times with the official ChoiceScript test tools.
It does not change the game, the Godot slice, the Python backend or the design doc. It only reads them.

Everything in the stories is fictional and sandbox-only. No real exploit, no real network.

## How to run it (plain version)

You need Python 3, Node.js and git. From the `college-hacker-game` folder:

```bash
cd choicescript_tests
python3 -m hbt_cs.run --seeds 200 --runs 20 --mutation-suite
```

The first run downloads the official ChoiceScript (pinned to one version) into `vendor/choicescript`. After that it takes
about two minutes. It prints a report and saves it to `reports/report.md` and `reports/report.json`.
Exit code 0 means no rule was broken. It also says how many deliberate bugs the tests caught.

The unit tests for the tester itself:

```bash
python3 -m unittest discover -s tests -t .
```

## What it does

1. **Generator** (`hbt_cs/gen.py`). You give it a seed number and optional tags. It writes a ChoiceScript game:
   `startup.txt` plus one scene per story beat, plus `lib.txt` with the shared rules. The same seed and tags always give the same files.
   ```bash
   python3 -m hbt_cs.gen --seed 7 --out generated/seed_0007 --tag time_of_day=night --tag npcs_present=mara
   ```
2. **Tags flow between scenes.** Tags become `*create` and `*set` variables, so a choice in one scene changes the options in the next.
   Tags you can set (anything you leave out is picked from the seed):

   | Tag | Meaning |
   |---|---|
   | `time_of_day` | `small_hours`, `morning`, `afternoon`, `evening`, `night`: when the story starts |
   | `location` | where Jules starts: `apartment`, `landing`, `laundromat`, `cafe`, `bus_stop`, `bench`, `noodle_bar`, `arcade` |
   | `npcs_present` | who is there at the start, like `mara+neighbor`. The generator finds a real minute where their schedules agree, or trims the list and tells you |
   | `athletic`, `studious`, `prankster` | Jules's habits: `low`, `mid`, `high` or a number 0 to 100. `habits=athletic+prankster` makes those two high |
   | `reputation` | `punch_up`, `neutral`, `troublemaker` |
   | `lab_passed` | the last-bus lab is already done and the tool is unlocked |
   | `clue_found` | the registrar clue is already found (this forces `lab_passed` and registrar pings) |
   | `registrar_pings` | the transit logs really contain the registrar sync-ping (`false` gives boring logs) |
   | `day1` | the story includes Moving Day |
   | `rushes_tool` | the transit tool beat can come before the lab (this is how the "still locked" path gets tested) |
   | `log_seed` | which seed the real backend uses to make the bus logs |

   Tags that cannot go together are fixed and listed as notes (for example `clue_found=true` needs `lab_passed=true`).
3. **Story beats it mixes**, all from the slice and design doc: Moving Day couch choice, the First Fall at the landing, Mara's cafe shift,
   the bag on the railing (punch-up, walk-away, pile-on), the last-bus lab on Jules's PC, the transit tool and the registrar/FreeCafeWifi clue,
   the laundromat, the bench, free-time wandering between beats, and the last bus at the end.
   Beat choices are weighted by tags (a high `prankster` makes the bag scene and pranks more likely, a high `athletic` unlocks the railing haul and First Fall, and so on).
4. **The slice and backend are read, not copied.** NPC schedules and their exact lines come from `godot_slice/scripts/npc_roster.gd`,
   spot names from `world_builder.gd`, bus times from the slice's bus code, and the lab answers, tool name and transit logs from the real
   `labs/` and `campus_os/` Python. If the slice changes, the next run follows it.

## Rules that must hold (each one stops the run if broken)

Checked twice: inside the ChoiceScript game with `*bug`, and again by Python reading the playthrough trace.

- NPCs never follow Jules. An NPC only appears where their own schedule puts them at that clock time.
- Mara only appears where her schedule puts her at that hour (the Moving Day cameo is a marked scripted exception).
- NPC lines are word for word the slice's lines.
- Nobody is scheduled inside Jules's private apartment.
- The transit tool only works after the lab is passed; the unlock matches the pass.
- A clue is only found by running the tool, on logs that really contain it.
- Nobody boards after the last bus leaves (23:45), and only while a bus is at the stop. Mara only rides the last bus.
- The clock never goes backwards or past midnight.
- First Fall only happens when athletic is 60 or more and the person who takes the fall is at the landing by schedule.
- Jules never punches down. Every hit lands on a punch-up target, never a bystander. Piling on (siding with the senior against the first-year, as the slice does) is allowed only with its cost: first-year standing drops and Mara's boundary stays up all day.

## Do the tests really catch bugs? (mutation suite)

`--mutation-suite` builds games with a deliberate bug (for example "Mara serves coffee at 3 a.m." or "pranksters can run the tool before the lab")
and checks each one is caught, twice: once by the in-game checks, and once with those switched off so only the Python trace checker is left.
`python3 -m hbt_cs.gen --mutate bus_after_cutoff ...` or `run --mutate NAME` lets you try one yourself.
Mutations: `npc_follows`, `mara_wrong_place`, `tool_without_lab`, `bus_after_cutoff`, `first_fall_low_athletic`, `punch_down`, `punch_mislabel`, `pile_on_free`, `boundary_ignored`.

## Real problems in the slice and backend

The run also checks the real Python backend and the slice data against the rules and lists real mismatches under "known issues"
(see `hbt_cs/checks.py` `KNOWN_ISSUES` for where and a suggested fix). They are reported but do not fail the run, unless you pass `--strict`.

## Handy options

```bash
python3 -m hbt_cs.run --seeds 10 --tag time_of_day=night --tag habits=athletic     # steer tags
python3 -m hbt_cs.run --seeds 5 --mutate punch_down                                # should FAIL; exit 0 means "it caught the bug"
python3 -m hbt_cs.run --start 1000 --seeds 100 --runs 30                           # other seeds
python3 -m hbt_cs.run --strict                                                     # known issues become failures
```

## Play a generated story by hand

```bash
python3 -m hbt_cs.gen --seed 7 --out vendor/choicescript/web/hbt_seed7 --playable   # no --trace: no test markers in the text
python3 -m http.server 8123 -d vendor/choicescript                                   # then open http://localhost:8123/web/hbt_seed7/index.html
```

## Files

- `hbt_cs/world.py` reads the slice and backend. `tags.py` fills and checks tags. `gen.py` writes the games. `checks.py` has the rule checks and the backend conformance checks. `run.py` runs everything and writes the report.
- `tests/` are the unit and integration tests. `reports/` holds the latest report. `generated/` keeps a few sample games (and games from failed runs). `vendor/choicescript/` is the official tool, cloned on first run.
