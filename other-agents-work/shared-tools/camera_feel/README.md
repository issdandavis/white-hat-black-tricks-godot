# camera_feel

Engine-free camera-feel math for third/first-person cameras: exact critically damped springs (frame-rate independent,
no overshoot), exponential dampers, angle springs, thumbstick deadzone + response curve + edge turn-boost, mouse
counts -> degrees, zoom-scaled aim sensitivity, FOV conversions and scope magnification, heart-rate / breath-hold aim
sway (theHunter-style), step-synced head-bob, look-ahead, shoulder clearance.

Stdlib-only Python 3.9+ reference + a Godot 4 GDScript port (`godot/cam_math.gd`, class `CamMath`) checked against the
same golden vectors. MIT, original work (spring maths after Daniel Holden's public "Spring-It-On" article).

| File | What |
|---|---|
| `camera_feel.py` | the reference functions + CLI |
| `vectors.json` | golden vectors (`camera_feel.py vectors --out vectors.json`); the Godot tests replay them |
| `godot/cam_math.gd` | canonical Godot port; `college-hacker-game/tools/camera_rig_godot/addon/camera_rig/cam_math.gd` is an identical copy (a test enforces it) |
| `tests/` | 41 pytest tests (math properties, frame-rate independence, CLI, port sync) |

```bash
python3 camera_feel.py settle --halflife 0.12        # how long a spring takes to settle (10 / 1 / 0.1 %)
python3 camera_feel.py curve --deadzone 0.18 --exponent 1.6 [--json]   # stick response table
python3 camera_feel.py vectors --out vectors.json     # regenerate after changing maths; copy to the addon's tests/
```
Exit codes: 0 ok, 2 bad input. Changing maths: edit both `camera_feel.py` and `godot/cam_math.gd`, regenerate vectors,
copy `godot/cam_math.gd` + `vectors.json` into the camera_rig addon, run `run_all_tests.sh` and the addon's verify.

Used by: White Hat, Black Tricks camera rig (`tools/camera_rig_godot`).
