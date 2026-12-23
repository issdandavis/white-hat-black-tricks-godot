# White Hat, Black Tricks: one-block slice (Godot prototype)

This is a small 3D starting point for the game. It is a **test build, not the real game**. It's made in **Godot 4.7.2** (free, about 120 MB) because the bot's computer can't run Unreal. Everything in it is made up, and all the "hacking" runs in a safe sandbox.

## What's in it
- **Moving Day intro cutscene** (about 69 s, `scenes/intro.tscn`). This is design doc beat 10. Jules gets off the bus with his dorm box and finds the free ugly green couch stamped *PROPERTY OF HARBOR COMMUNITY COLLEGE*. He bets Mara a latte that it'll fit, they carry it up the stairs, and it jams on the landing. Mara sits on it, and the upstairs neighbor brings out two sodas. Then you choose: **keep wrestling the couch** or **sit and meet him**. The sky goes from golden afternoon to neon night, and the dialogue shows as captions. Press Esc, Enter or Space to skip it.
- **The block** (`scenes/main.tscn`):
  - Harbor Coin Laundry, with Jules's apartment upstairs (built like a dollhouse, open on top so the camera can see in).
  - Cafe Row Coffee (Mara's cafe).
  - The Cafe Row last-bus stop, plus a bus that runs on a timetable. The last one leaves at 23:45.
  - Shops across the street, and the shiny new "Harbor State University" sign with a sticker that says *(it's still the community college)*.
- **Jules**: you control him directly in third person, Sims 2 console style.
- **Day and night clock**: it starts at 14:00 on Day 1 of Summer. Neon signs and street lamps light up at night.
- **People with their own day**: Mara, the laundry attendant, a jogger and the upstairs neighbor all follow their own schedules. They walk between the cafe, the laundromat, the bench, the bus stop, the arcade and so on. They **never follow you**. Where they go comes only from their schedule, never from where Jules is. Walk up to someone and press E to hear what they'd say at that time of day.
- **Jules's PC** (upstairs, at the desk; press E) opens the **CampusOS terminal**. It talks to the Python backend in `../campus_os`:
  - `status`: checks the backend is running
  - `lab`: opens the "last bus runs empty?" Python lab in a code editor
  - `submit`: sends your code to the sandbox grader. Passing it unlocks the bus tool
  - `transit`: runs the bus-log tool (`harbornet_transit_log_parser`)
  - `run 6*7`: tiny Python, run in the sandbox
  - If the backend isn't running, the terminal says so and tells you how to start it. Nothing crashes.

## Controls
WASD move · Shift run · Space jump · click, then move the mouse (or use the arrow keys) for the camera · **E** talk/use/sit · **T** skip ahead 1 hour · **[ ]** slow down or speed up the clock · F1 hide help · Esc frees the mouse or closes the PC

## Open it on your PC (Windows)
1. Download **Godot 4.7.2 (standard, not .NET)** from https://godotengine.org/download/archive/ and unzip it anywhere. There's no installer.
2. Copy this whole `college-hacker-game` folder to your PC (the zip on the bot computer, or Dropbox).
3. Open Godot, click **Import**, pick `college-hacker-game/godot_slice/project.godot`, then press **F5** to play. The intro plays first, then you're on the block. To skip straight to the block, open `scenes/main.tscn` and press **F6**.
4. To make the PC terminal work, open a terminal in the `college-hacker-game` folder and run `python3 -m campus_os serve` (on Windows: `py -m campus_os serve`). Leave it open while you play. It only listens on your own computer (127.0.0.1:8765).

Quicker option: `../windows-export/WhiteHatBlackTricks.exe` is a ready-made Windows build. Windows may warn that it's unsigned; click "More info", then "Run anyway". Start `campus_os serve` first if you want the PC to work.

Browser version: `../web-export/` (serve it with `python3 -m http.server -d web-export 8060`, then open http://localhost:8060). In the browser, the PC terminal will say **CampusOS offline**. That's on purpose: the backend doesn't let web pages call it, so random websites can't run code on your computer. Use the desktop build to try the PC.

## Rendering the intro to video (bot computer, no GPU)
```bash
cd godot_slice
xvfb-run -a -s "-screen 0 1280x720x24" godot --path . --resolution 1280x720 \
  --write-movie ../renders/work/intro.avi --fixed-fps 30 res://scenes/intro.tscn
ffmpeg -y -i ../renders/work/intro.avi -c:v libx264 -pix_fmt yuv420p -crf 20 -an ../renders/intro_cutscene.mp4
```
It renders at about a quarter of real-time speed in software (about 4.5 minutes for the 69-second intro).

## Screenshots and checks
- `godot --path . res://scenes/main.tscn -- --shots` (under xvfb-run) saves screenshots to `../screenshots-slice/`.
- `tests/run_checks.sh` imports the project, smoke-tests the block, and runs the intro headless.

## Files
`scripts/world_builder.gd` builds the block · `player.gd` is Jules · `person.gd` is the blocky character model · `npc.gd` and `npc_roster.gd` are the townspeople and their schedules · `day_night.gd` is the clock and sky · `terminal.gd` and `campus_bridge.gd` are the PC and the backend link · `intro.gd` is the Moving Day cutscene · `main.gd` ties it all together.

## Not done yet (next steps)
Real character models and animation (these are blocks), sound and music, the punch-up on the cafe steps, the last-bus essay and hearing, actually riding the bus, lunch with Mara on the fixed-clock rule, the couch-jam choice being playable (right now it's in the cutscene only), saving the game, and controller support. Names for the attendant, the jogger and the neighbor are placeholders. The Unreal 5.8 version is still the long-term plan. This prototype is for trying out ideas fast.
