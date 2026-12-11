class_name CamRigModes
extends RefCounted
## Mode presets (MIT, original). A preset is the RESTING shape of the rig; CameraRig springs every field toward it.
## Fields: arm (m), height (pivot above the target origin, m), shoulder (sideways, m; sign comes from the shoulder
## setting), fov_add (deg on top of the settings FOV; first person uses fov_first_person), pitch_min/max (rad),
## pitch_bias (rad, added look-up), lead (look-ahead seconds), halflife (s, how fast the rig morphs INTO this mode),
## follow_hl (s, pivot follow smoothing), body (true = keep the body visible), first_person (bool).
## OTS on-foot shape follows Graphy 2's Dec 11 loco_v2 follow camera (CAM_V2 in their player.gd: walk 3.8 m / h 1.38,
## jog 4.1 / 1.4, sprint 4.5 / 1.4, fov 58 -> 65, talk 3.0 / 1.55 / 50, rest pitch -0.12) so the two agree when both
## are in. The older v10 §8 table (4.2 / 4.8 / 5.4) is kept as GAIT_SHAPE_V10.

const OTS := "ots"
const FIRST_PERSON := "first_person"
const CLIMB := "climb"
const AIM := "aim"
const FRAMING := "framing"       # dialogue / sit / cutscene: driven by frame_* calls, not by the POV cycle
const POV_CYCLE := [OTS, FIRST_PERSON]

const PRESETS := {
	"ots": {"arm": 3.8, "height": 1.4, "shoulder": 0.45, "fov_add": 0.0, "pitch_min": -1.2, "pitch_max": 0.45,
			"pitch_bias": 0.0, "lead": 0.22, "halflife": 0.16, "follow_hl": 0.06, "body": true, "first_person": false},
	"first_person": {"arm": 0.0, "height": 1.64, "shoulder": 0.0, "fov_add": 0.0, "pitch_min": -1.45, "pitch_max": 1.35,
			"pitch_bias": 0.0, "lead": 0.0, "halflife": 0.12, "follow_hl": 0.0, "body": false, "first_person": true},
	# climb: BotW / Jusant style pull-back; the camera sits further out and lower than the climber and looks UP the
	# wall so the next holds are in frame (pitch_bias), wider FOV for the route.
	"climb": {"arm": 6.2, "height": 1.2, "shoulder": 0.25, "fov_add": 6.0, "pitch_min": -0.9, "pitch_max": 0.95,
			"pitch_bias": 0.32, "lead": 0.0, "halflife": 0.35, "follow_hl": 0.12, "body": true, "first_person": false},
	# aim (third person): tight over-the-shoulder; fov comes from magnification (fov_add ignored while aiming)
	"aim": {"arm": 1.55, "height": 1.62, "shoulder": 0.62, "fov_add": 0.0, "pitch_min": -1.3, "pitch_max": 1.2,
			"pitch_bias": 0.0, "lead": 0.0, "halflife": 0.09, "follow_hl": 0.03, "body": true, "first_person": false},
	"framing": {"arm": 3.0, "height": 1.6, "shoulder": 0.55, "fov_add": -12.0, "pitch_min": -1.2, "pitch_max": 0.6,
			"pitch_bias": 0.0, "lead": 0.0, "halflife": 0.45, "follow_hl": 0.2, "body": true, "first_person": false},
}

## Modifiers applied on top of the active preset (multiplied/added by CameraRig).
const CROUCH := {"arm_mul": 0.82, "height_add": -0.55, "fov_add": -3.0}
const SPRINT_FOV_KICK := 7.0          # degrees from walk -> full sprint speed (scaled by settings.fov_kick); CAM_V2 58 -> 65
const KICK_FROM := 1.5                # m/s where the kick starts (walk) ...
const KICK_FULL := 5.2                # ... and where it is full (sprint)
const ALERT := {"arm_add": 0.6, "fov_add": 4.0}   # hint "alert" 0..1 (prefect nearby + trouble): see more of the area
## OTS shape by gait: [arm m, pivot height m]. CameraRig.gait_shape starts as a copy; swap in GAIT_SHAPE_V10 if wanted.
const GAIT_SHAPE := {"idle": [3.8, 1.38], "walk": [3.8, 1.38], "jog": [4.1, 1.4], "sprint": [4.5, 1.4]}
const GAIT_SHAPE_V10 := {"idle": [4.2, 1.55], "walk": [4.2, 1.55], "jog": [4.8, 1.5], "sprint": [5.4, 1.45]}
const REST_PITCH := -0.12             # loco_v2 default look pitch

static func get_preset(mode: String) -> Dictionary:
	return PRESETS.get(mode, PRESETS[OTS])

static func is_mode(mode: String) -> bool:
	return PRESETS.has(mode)

static func next_pov(current: String) -> String:
	var i := POV_CYCLE.find(current)
	return POV_CYCLE[(i + 1) % POV_CYCLE.size()] if i >= 0 else OTS
