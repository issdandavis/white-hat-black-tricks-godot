p='/workspace/college-hacker-game/godot_slice/scripts/fp_body_edit.gd'
s=open(p).read()
a='var _prev_btn := {}\n'
assert s.count(a)==1 and '_pad_saved' not in s
add = '''var _pad_saved := {}          # pad events lifted from gameplay actions while the gamepad is the edit device
var _pad_look := false        # gamepad moved the view last: FP look comes from the right stick, not the mouse
# XR (headset) state
var xr_active := false
var xr_tried := false
var xr_origin: XROrigin3D
var xr_cam: XRCamera3D
var xr_hands: Array = []      # XRController3D left/right
var xr_status := "not tried"
var _xr_dwell := 0.0
var _xr_gaze_part := -1
var _xr_adjust_t := 0.0
var _xr_btn := {}
# AI self-model
var ai_avoid := true
var ai_log: Array = []        # [{t, part, channel, delta, reason}]
var ai_offsets := {}          # bone -> {"rot": [x,y,z] deg, "off": [x,y,z] m} avoidance layer (not saved, decays)
var ai_hand_offsets := {}     # "l"/"r" -> extra curl for avoidance
var _ai_t := 0.0
var ai_frames_adjusted := 0
'''
s=s.replace(a,a+add,1)
open(p,'w').write(s)
print("ok")
