#!/usr/bin/env python3
"""Generates hbt_controls.json (the White Hat, Black Tricks controls script) so the four-way walk scenarios,
shared lane setup and tolerances live in one readable place. Edit THIS file, run it, then re-record the baseline.

    python3 hbt_controls_gen.py            # rewrites hbt_controls.json next to this file

Format: /workspace/shared-tools/controls_regression/FORMAT.md. Original work (MIT-compatible).
"""
import json
import math
import sys
from pathlib import Path
PI = math.pi
def v3(x,y,z): return {"v3":[x,y,z]}
LANE = (-30.0, 0.1, -1.5)
def lane_setup(yaw, face, pos=LANE, gait_clear=True):
    return [
        {"op":"set","node":"$player","prop":"frozen","value":False},
        {"op":"call","node":"$player","method":"set_gait","args":[""]},
        {"op":"call","node":"$player","method":"stand_up","args":[v3(*pos)]},
        {"op":"set","node":"$player","prop":"velocity","value":v3(0,0,0)},
        {"op":"set","node":"$player","prop":"yaw","value":yaw},
        {"op":"set","node":"$player","prop":"pitch","value":-0.35},
        {"op":"set","node":"$player","prop":"model.rotation","value":v3(0,face,0)},
    ]
def K(t,key,pressed=True): return {"t":t,"op":"key","key":key,"pressed":pressed}

probes = {
 "pos":{"node":"$player","expr":"global_position"}, "vel":{"node":"$player","expr":"velocity"},
 "yaw":{"node":"$player","expr":"yaw"}, "pitch":{"node":"$player","expr":"pitch"},
 "gait":{"node":"$player","expr":"gait"}, "frozen":{"node":"$player","expr":"frozen"},
 "seated":{"node":"$player","expr":"seated"}, "on_floor":{"node":"$player","expr":"is_on_floor()"},
 "skid_t":{"node":"$player","expr":"skid_t"}, "low_cam":{"node":"$player","expr":"low_cam"},
 "cam":{"node":"$player","expr":"camera.global_position"}, "cam_current":{"node":"$player","expr":"camera.current"},
 "spring_len":{"node":"$player","expr":"spring.spring_length"},
 "focus":{"node":".","expr":"_focus"}, "hint":{"node":".","expr":"hud_hint.text","volatile":True},
 "term_open":{"node":".","expr":"terminal.is_open"},
 "talk":{"node":".","expr":"hud_talk.text"}, "talking":{"node":".","expr":"hud_talk.text.length()"},
}
S = []
def walk(sid, desc, keys, yaw, face, dirxz, extra_setup=None):
    tl = [K(0.2,k) for k in keys] + [K(2.2,k,False) for k in keys]
    S.append({"id":sid,"control":"walk","description":desc,"duration":2.8,
      "setup":lane_setup(yaw,face)+(extra_setup or []),"timeline":tl,
      "metrics":{
        "plateau_speed":{"fn":"mean_hspeed","probe":"vel","t0":1.0,"t1":2.2,"track":{"abs":0.05,"rel":0.03}},
        "top_speed":{"fn":"max_hspeed","probe":"vel","t0":0.2,"t1":2.2},
        "heading_dot":{"fn":"heading_dot","probe":"pos","t0":0.2,"t1":2.4,"dir":dirxz},
        "lateral_drift":{"fn":"lateral_drift","probe":"pos","t0":0.2,"t1":2.4,"dir":dirxz},
        "distance":{"fn":"distance","probe":"pos","t0":0.2,"t1":2.4,"track":{"abs":0.15,"rel":0.05}},
        "time_to_speed":{"fn":"time_to_hspeed","probe":"vel","t0":0.2,"t1":2.2,"value":1.45,"track":{"abs":0.08,"rel":0.2}},
        "stopped_speed":{"fn":"final_hspeed","probe":"vel"}},
      "asserts":[
        {"metric":"plateau_speed","op":"approx","value":1.5,"tol":0.1,"why":"walk speed is 1.5 m/s (player.gd WALK)"},
        {"metric":"top_speed","op":"le","value":1.65,"why":"no overshoot"},
        {"metric":"heading_dot","op":"ge","value":0.995,"why":"moves the expected way"},
        {"metric":"lateral_drift","op":"le","value":0.15},
        {"metric":"time_to_speed","op":"between","value":[0.2,1.6],"why":"reaches walk speed"},
        {"metric":"stopped_speed","op":"le","value":0.05,"why":"stops after release"}]})
walk("walk_forward","W at camera yaw 0 walks away from the camera (-Z).",["W"],0.0,PI,[0,-1])
walk("walk_back","S at yaw 0 walks toward the camera (+Z).",["S"],0.0,0.0,[0,1])
walk("walk_left","A at yaw 0 strafes -X.",["A"],0.0,-PI/2,[-1,0])
walk("walk_right","D at yaw 0 strafes +X.",["D"],0.0,PI/2,[1,0])
walk("walk_camera_relative","W with the camera yawed -90 deg walks +X (movement is camera-relative).",["W"],-PI/2,PI/2,[1,0])
# diagonal: normalised
S.append({"id":"walk_diagonal","control":"walk","description":"W+D together is normalised: same speed as straight, not 1.41x.","duration":2.8,
  "setup":lane_setup(0.0,3*PI/4),"timeline":[K(0.2,"W"),K(0.2,"D"),K(2.2,"W",False),K(2.2,"D",False)],
  "metrics":{"plateau_speed":{"fn":"mean_hspeed","probe":"vel","t0":1.0,"t1":2.2,"track":True},
             "heading_dot":{"fn":"heading_dot","probe":"pos","t0":0.2,"t1":2.4,"dir":[0.7071,-0.7071]}},
  "asserts":[{"metric":"plateau_speed","op":"approx","value":1.5,"tol":0.1},
             {"metric":"heading_dot","op":"ge","value":0.99}]})
S.append({"id":"walk_turn_in_place","control":"walk","description":"Starting a walk 90 deg away from where Jules faces plays a turn-in-place first; he must still get moving within 0.9 s.","duration":2.5,
  "setup":lane_setup(0.0,0.0),"timeline":[K(0.2,"D"),K(2.2,"D",False)],
  "metrics":{"start_delay":{"fn":"time_to_hspeed","probe":"vel","t0":0.0,"t1":2.2,"value":0.3,"track":{"abs":0.1,"rel":0.15}},
             "heading_dot":{"fn":"heading_dot","probe":"pos","t0":0.0,"t1":2.4,"dir":[1,0]}},
  "asserts":[{"metric":"start_delay","op":"between","value":[0.3,1.1],"why":"turn clip (0.55 s) then accelerates"},
             {"metric":"heading_dot","op":"ge","value":0.99}]})
S.append({"id":"walk_ignored_when_frozen","control":"walk","description":"A frozen player (menu, terminal, cutscene) ignores movement keys.","duration":1.5,
  "setup":lane_setup(0.0,PI/2)+[{"op":"set","node":"$player","prop":"frozen","value":True}],
  "timeline":[K(0.2,"D"),K(1.2,"D",False)],
  "teardown":[{"op":"set","node":"$player","prop":"frozen","value":False}],
  "metrics":{"distance":{"fn":"distance","probe":"pos"},"top_speed":{"fn":"max_hspeed","probe":"vel"}},
  "asserts":[{"metric":"distance","op":"le","value":0.05},{"metric":"top_speed","op":"le","value":0.05}]})

# ---- sprint / run
S.append({"id":"jog_hold_run","control":"sprint","description":"Hold Shift + D: jog at 3.3 m/s.","duration":3.0,
  "setup":lane_setup(0.0,PI/2),"timeline":[K(0.2,"Shift"),K(0.2,"D"),K(2.2,"D",False),K(2.2,"Shift",False)],
  "metrics":{"plateau_speed":{"fn":"mean_hspeed","probe":"vel","t0":1.2,"t1":2.2,"track":True},
             "gait":{"fn":"final_string","probe":"gait","t0":1.5,"t1":2.2},
             "ratio_to_walk":{"fn":"const","value":0}},
  "asserts":[{"metric":"plateau_speed","op":"approx","value":3.3,"tol":0.15,"why":"JOG = 3.3 m/s"},
             {"metric":"gait","op":"eq","value":"jog"},
             {"metric":"plateau_speed","op":"gt","value":{"ref":"walk_right.plateau_speed","mul":2.0},"why":"clearly faster than walk"}]})
S[-1]["metrics"].pop("ratio_to_walk")
S.append({"id":"sprint_double_tap","control":"sprint","description":"Tap Shift, release, press Shift again within 0.32 s while moving: sprint at 5.2 m/s, then the skid when released.","duration":5.0,
  "setup":lane_setup(0.0,PI/2),
  "timeline":[K(0.2,"Shift"),K(0.3,"Shift",False),K(0.4,"Shift"),K(0.4,"D"),K(3.0,"D",False),K(3.0,"Shift",False)],
  "metrics":{"plateau_speed":{"fn":"mean_hspeed","probe":"vel","t0":2.0,"t1":2.9,"track":True},
             "top_speed":{"fn":"max_hspeed","probe":"vel","t0":0.4,"t1":3.0},
             "gait":{"fn":"final_string","probe":"gait","t0":2.0,"t1":2.9},
             "time_to_sprint":{"fn":"time_to_hspeed","probe":"vel","t0":0.4,"t1":3.0,"value":5.15,"track":{"abs":0.1,"rel":0.15}},
             "skid_played":{"fn":"max","probe":"skid_t","t0":3.0,"t1":5.0},
             "heading_dot":{"fn":"heading_dot","probe":"pos","t0":0.4,"t1":3.0,"dir":[1,0]},
             "stopped_speed":{"fn":"final_hspeed","probe":"vel"}},
  "asserts":[{"metric":"plateau_speed","op":"approx","value":5.2,"tol":0.2,"why":"SPRINT = 5.2 m/s"},
             {"metric":"plateau_speed","op":"gt","value":{"ref":"walk_right.plateau_speed","mul":3.0},"why":"sprint is more than 3x walk"},
             {"metric":"plateau_speed","op":"gt","value":{"ref":"jog_hold_run.plateau_speed","mul":1.4},"why":"sprint is clearly above jog"},
             {"metric":"gait","op":"eq","value":"sprint"},
             {"metric":"time_to_sprint","op":"between","value":[0.5,2.5],"why":"builds up in about a second"},
             {"metric":"skid_played","op":"gt","value":0.0,"why":"letting go of a sprint plays the run_stop skid"},
             {"metric":"heading_dot","op":"ge","value":0.99},
             {"metric":"stopped_speed","op":"le","value":0.05,"why":"skid ends in a stop"}]})
S.append({"id":"sprint_slow_second_tap","control":"sprint","description":"Second Shift press 0.6 s after the first is outside the 0.32 s window: jog, not sprint.","duration":3.0,
  "setup":lane_setup(0.0,PI/2),
  "timeline":[K(0.2,"Shift"),K(0.3,"Shift",False),K(0.9,"Shift"),K(0.9,"D"),K(2.5,"D",False),K(2.5,"Shift",False)],
  "metrics":{"plateau_speed":{"fn":"mean_hspeed","probe":"vel","t0":1.8,"t1":2.4,"track":True},
             "gait":{"fn":"final_string","probe":"gait","t0":1.8,"t1":2.4}},
  "asserts":[{"metric":"gait","op":"eq","value":"jog"},{"metric":"plateau_speed","op":"approx","value":3.3,"tol":0.2}]})

# ---- interact
PCPOS = (-4.6, 3.6, -11.7)
pc_setup = [
 {"op":"set","node":"$player","prop":"frozen","value":False},
 {"op":"call","node":"$player","method":"set_gait","args":[""]},
 {"op":"call","node":"$player","method":"stand_up","args":[v3(*PCPOS)]},
 {"op":"set","node":"$player","prop":"velocity","value":v3(0,0,0)}]
S.append({"id":"interact_pc","control":"interact","description":"Standing at Jules's PC the prompt shows; E opens CampusOS and freezes the player; Esc closes it (signal).","duration":2.5,
  "setup":pc_setup,
  "timeline":[K(0.5,"E"),K(0.6,"E",False),K(1.5,"Escape"),K(1.6,"Escape",False)],
  "teardown":[{"op":"call","node":"$terminal","method":"close"},{"op":"set","node":"$player","prop":"frozen","value":False}],
  "metrics":{"prompt_seen":{"fn":"any_string","probe":"hint","t0":0.0,"t1":0.45,"contains":"use your PC"},
             "focus_before":{"fn":"final_string","probe":"focus","t0":0.0,"t1":0.45},
             "opened_after":{"fn":"first_true_time","probe":"term_open","t0":0.0},
             "frozen_when_open":{"fn":"any_true","probe":"frozen","t0":0.7,"t1":1.4},
             "closed_count":{"fn":"signal_count","id":"terminal_closed"},
             "open_at_end":{"fn":"last","probe":"term_open"}},
  "asserts":[{"metric":"prompt_seen","op":"true","why":"[E] prompt is on screen before pressing"},
             {"metric":"focus_before","op":"eq","value":"pc"},
             {"metric":"opened_after","op":"between","value":[0.5,0.8],"why":"opens within 0.3 s of the E press"},
             {"metric":"frozen_when_open","op":"true"},
             {"metric":"closed_count","op":"eq","value":1,"why":"terminal.closed fires once on Esc"},
             {"metric":"open_at_end","op":"false"}]})
S[-1]["metrics"]["opened_after"]["track"]={"abs":0.05,"rel":0.1}
S.append({"id":"interact_talk_npc","control":"interact","description":"Standing 1 m from the bus driver (town NPC), the prompt reads [E] talk to ...; E makes him speak (HUD line) without freezing Jules.","duration":1.5,
  "setup":[{"op":"set","node":"$player","prop":"frozen","value":False},{"op":"call","node":"$player","method":"set_gait","args":[""]},
           {"op":"call","node":"$player","method":"stand_up","args":[{"from":{"node":".","expr":"town_npcs[2].global_position"},"add":v3(1.0,0.1,0.0)}]},
           {"op":"set","node":"$player","prop":"velocity","value":v3(0,0,0)}],
  "timeline":[K(0.5,"E"),K(0.6,"E",False)],
  "metrics":{"prompt_seen":{"fn":"any_string","probe":"hint","t0":0.0,"t1":0.45,"contains":"talk to"},
             "focus_before":{"fn":"final_string","probe":"focus","t0":0.0,"t1":0.45},
             "spoke_before":{"fn":"max","probe":"talking","t0":0.0,"t1":0.45},
             "spoke_after":{"fn":"first_true_time","probe":"talking","t0":0.45},
             "frozen_ever":{"fn":"any_true","probe":"frozen"}},
  "asserts":[{"metric":"prompt_seen","op":"true"},{"metric":"focus_before","op":"contains","value":"town:"},
             {"metric":"spoke_before","op":"eq","value":0,"why":"nothing said before E"},
             {"metric":"spoke_after","op":"between","value":[0.5,0.8],"why":"he speaks within 0.3 s of the E press"},
             {"metric":"frozen_ever","op":"false"}]})
S.append({"id":"interact_nothing_nearby","control":"interact","description":"E on an empty street does nothing: no focus, no terminal, still free to move.","duration":1.5,
  "setup":lane_setup(0.0,0.0),"timeline":[K(0.3,"E"),K(0.4,"E",False)],
  "metrics":{"focus":{"fn":"final_string","probe":"focus"},"term_ever":{"fn":"any_true","probe":"term_open"},
             "frozen_ever":{"fn":"any_true","probe":"frozen"},"seated_ever":{"fn":"any_true","probe":"seated"},
             "moved":{"fn":"distance","probe":"pos"}},
  "asserts":[{"metric":"focus","op":"eq","value":""},{"metric":"term_ever","op":"false"},
             {"metric":"frozen_ever","op":"false"},{"metric":"seated_ever","op":"false"},{"metric":"moved","op":"le","value":0.05}]})

# ---- camera
def cam_follow_metrics(t0,t1):
    return {"follow_distance":{"fn":"follow_distance","target":"pos","cam":"cam","t0":t0,"t1":t1,"track":{"abs":0.15,"rel":0.05}},
            "follow_alignment":{"fn":"follow_alignment","target":"pos","cam":"cam","yaw":"yaw","t0":t0,"t1":t1}}
S.append({"id":"camera_rig_idle","control":"camera","description":"At rest the camera is the current one and sits about 4 m behind and above Jules, directly behind the yaw.","duration":1.5,
  "setup":lane_setup(0.0,0.0),
  "metrics":dict(cam_follow_metrics(0.8,1.5),**{"current":{"fn":"min","probe":"cam_current","t0":0.5},"spring":{"fn":"last","probe":"spring_len","track":{"abs":0.1,"rel":0.03}}}),
  "asserts":[{"metric":"current","op":"true"},{"metric":"follow_distance","op":"between","value":[2.5,5.5]},
             {"metric":"follow_alignment","op":"ge","value":0.98,"why":"camera is behind the player for this yaw"}]})
S.append({"id":"camera_rig_yawed","control":"camera","description":"Same at yaw 2.0 rad: the rig swings round with the yaw.","duration":1.5,
  "setup":lane_setup(2.0,0.0),"metrics":cam_follow_metrics(0.8,1.5),
  "asserts":[{"metric":"follow_distance","op":"between","value":[2.5,5.5]},{"metric":"follow_alignment","op":"ge","value":0.98}]})
S.append({"id":"camera_right_stick","control":"camera","description":"Right stick fully right for 1 s turns the camera by -2.2 rad (yaw -= 2.2 * dt).","duration":2.0,
  "setup":lane_setup(0.0,0.0),
  "timeline":[{"t":0.2,"op":"joy_axis","axis":"right_x","value":1.0},{"t":1.2,"op":"joy_axis","axis":"right_x","value":0.0}],
  "metrics":dict(cam_follow_metrics(1.7,2.0),**{"yaw_delta":{"fn":"delta","probe":"yaw","t0":0.0,"t1":2.0,"track":{"abs":0.03,"rel":0.02}},
        "pitch_delta":{"fn":"delta","probe":"pitch","t0":0.0,"t1":2.0}}),
  "asserts":[{"metric":"yaw_delta","op":"approx","value":-2.2,"tol":0.1,"why":"2.2 rad/s"},{"metric":"pitch_delta","op":"approx","value":0.0,"tol":0.001},
             {"metric":"follow_alignment","op":"ge","value":0.98,"why":"camera followed the new yaw"}]})
S.append({"id":"camera_right_stick_half","control":"camera","description":"Half stick is half speed (deadzone 0.25 re-mapped): yaw -1.1 rad/s after the deadzone curve.","duration":2.0,
  "setup":lane_setup(0.0,0.0),
  "timeline":[{"t":0.2,"op":"joy_axis","axis":"right_x","value":0.625},{"t":1.2,"op":"joy_axis","axis":"right_x","value":0.0}],
  "metrics":{"yaw_delta":{"fn":"delta","probe":"yaw","t0":0.0,"t1":2.0,"track":{"abs":0.03,"rel":0.02}}},
  "asserts":[{"metric":"yaw_delta","op":"approx","value":-1.1,"tol":0.1}]})
S.append({"id":"camera_arrow_keys","control":"camera","description":"Left arrow 1 s turns +2.2 rad; Up arrow tilts up.","duration":3.0,
  "setup":lane_setup(0.0,0.0),
  "timeline":[K(0.2,"Left"),K(1.2,"Left",False),K(1.5,"Up"),K(1.9,"Up",False)],
  "metrics":{"yaw_delta":{"fn":"delta","probe":"yaw","t0":0.0,"t1":1.4,"track":{"abs":0.03,"rel":0.02}},
             "pitch_delta":{"fn":"delta","probe":"pitch","t0":1.4,"t1":3.0,"track":{"abs":0.03,"rel":0.05}}},
  "asserts":[{"metric":"yaw_delta","op":"approx","value":2.2,"tol":0.1},{"metric":"pitch_delta","op":"approx","value":0.6,"tol":0.1,"why":"1.5 rad/s for 0.4 s"}]})
S.append({"id":"camera_pitch_clamp_up","control":"camera","description":"Holding look-up for 3 s stops at the +0.25 rad clamp and never passes it.","duration":3.5,
  "setup":lane_setup(0.0,0.0),"timeline":[K(0.2,"Up"),K(3.2,"Up",False)],
  "metrics":{"pitch_max":{"fn":"max","probe":"pitch","track":{"abs":0.001,"rel":0.0}},"pitch_end":{"fn":"last","probe":"pitch"}},
  "asserts":[{"metric":"pitch_max","op":"le","value":0.2501},{"metric":"pitch_end","op":"approx","value":0.25,"tol":0.002}]})
S.append({"id":"camera_pitch_clamp_down","control":"camera","description":"Holding look-down for 3 s stops at the -1.2 rad clamp and never passes it.","duration":3.5,
  "setup":lane_setup(0.0,0.0),"timeline":[K(0.2,"Down"),K(3.2,"Down",False)],
  "metrics":{"pitch_min":{"fn":"min","probe":"pitch","track":{"abs":0.001,"rel":0.0}},"pitch_end":{"fn":"last","probe":"pitch"}},
  "asserts":[{"metric":"pitch_min","op":"ge","value":-1.2001},{"metric":"pitch_end","op":"approx","value":-1.2,"tol":0.002}]})
mm = [{"t":0.5,"op":"mouse_button","button":"right","pressed":True}] + \
     [{"t":0.6,"op":"mouse_motion","dx":20,"dy":-10,"repeat":10,"every_ticks":3}] + \
     [{"t":1.4,"op":"mouse_button","button":"right","pressed":False}]
S.append({"id":"camera_mouse_right_button","control":"camera","description":"Hold right mouse and drag: 10 moves of (+20, -10) px give yaw -1.0 (0.005/px) and pitch +0.4 (0.004/px).","duration":2.0,
  "setup":lane_setup(0.0,0.0),"timeline":mm,
  "metrics":{"yaw_delta":{"fn":"delta","probe":"yaw","track":{"abs":0.02,"rel":0.02}},"pitch_delta":{"fn":"delta","probe":"pitch","track":{"abs":0.02,"rel":0.02}}},
  "asserts":[{"metric":"yaw_delta","op":"approx","value":-1.0,"tol":0.05},{"metric":"pitch_delta","op":"approx","value":0.4,"tol":0.05}]})
mm2 = [{"t":0.5,"op":"mouse_button","button":"right","pressed":True}] + \
      [{"t":0.6,"op":"mouse_motion","dx":0,"dy":-40,"repeat":30,"every_ticks":2}] + \
      [{"t":1.8,"op":"mouse_motion","dx":0,"dy":60,"repeat":40,"every_ticks":2}] + \
      [{"t":3.3,"op":"mouse_button","button":"right","pressed":False}]
S.append({"id":"camera_mouse_pitch_clamps","control":"camera","description":"Mouse drag far up then far down pins pitch at +0.25 then -1.2, never beyond.","duration":3.5,
  "setup":lane_setup(0.0,0.0),"timeline":mm2,
  "metrics":{"pitch_max":{"fn":"max","probe":"pitch","track":{"abs":0.001,"rel":0.0}},"pitch_min":{"fn":"min","probe":"pitch","track":{"abs":0.001,"rel":0.0}}},
  "asserts":[{"metric":"pitch_max","op":"between","value":[0.249,0.2501]},{"metric":"pitch_min","op":"between","value":[-1.2001,-1.199]}]})
S.append({"id":"camera_mouse_needs_button","control":"camera","description":"Mouse motion without right button (and no captured cursor) does not turn the camera.","duration":1.5,
  "setup":lane_setup(0.0,0.0),
  "timeline":[{"t":0.3,"op":"mouse_motion","dx":50,"dy":-30,"repeat":10,"every_ticks":3}],
  "metrics":{"yaw_delta":{"fn":"delta","probe":"yaw"},"pitch_delta":{"fn":"delta","probe":"pitch"}},
  "asserts":[{"metric":"yaw_delta","op":"approx","value":0.0,"tol":0.0001},{"metric":"pitch_delta","op":"approx","value":0.0,"tol":0.0001}]})
S.append({"id":"camera_low_toggle","control":"camera","description":"C toggles the low camera: it drops closer to Jules, and C again restores it.","duration":4.0,
  "setup":lane_setup(0.0,0.0),
  "timeline":[K(0.3,"C"),K(0.4,"C",False),K(2.3,"C"),K(2.4,"C",False)],
  "metrics":{"normal_distance":{"fn":"follow_distance","target":"pos","cam":"cam","t0":0.0,"t1":0.25,"track":{"abs":0.15,"rel":0.05}},
             "low_distance":{"fn":"follow_distance","target":"pos","cam":"cam","t0":1.8,"t1":2.25,"track":{"abs":0.15,"rel":0.05}},
             "restored_distance":{"fn":"follow_distance","target":"pos","cam":"cam","t0":3.6,"t1":4.0},
             "low_flag":{"fn":"any_true","probe":"low_cam","t0":1.0,"t1":2.2},
             "end_flag":{"fn":"last","probe":"low_cam"}},
  "asserts":[{"metric":"low_flag","op":"true"},{"metric":"low_distance","op":"lt","value":{"ref":"normal_distance","mul":0.8}},
             {"metric":"end_flag","op":"false"},{"metric":"restored_distance","op":"approx","value":{"ref":"normal_distance"},"tol":0.4}]})
S.append({"id":"camera_follows_walk","control":"camera","description":"While walking the camera keeps its distance and stays behind the yaw (damped follow does not drift away).","duration":3.0,
  "setup":lane_setup(0.0,PI/2),"timeline":[K(0.2,"D"),K(2.2,"D",False)],
  "metrics":{"follow_distance":{"fn":"follow_distance","target":"pos","cam":"cam","t0":0.0,"t1":3.0,"track":{"abs":0.2,"rel":0.05}},
             "max_gap":{"fn":"max","probe":"spring_len"}},
  "asserts":[{"metric":"follow_distance","op":"between","value":[2.5,6.0]}]})
spec = {"format":"controls-regression/1","name":"hbt_controls",
  "description":"White Hat, Black Tricks: walk, sprint, interact and camera controls through real input events.",
  "main_scene":"res://scenes/main.tscn","game_args":["--day1","--no-cutscene"],
  "physics_hz":60,"seed":1337,"boot_ticks":120,"window_size":[1280,720],
  "bindings":{"move_forward":["W"],"move_back":["S"],"move_left":["A"],"move_right":["D"],
              "cam_left":["Left"],"cam_right":["Right"],"cam_up":["Up"],"cam_down":["Down"],
              "run":["Shift"],"jump":["Space"],"interact":["E"],"low_cam":["C"]},
  "probes":probes,
  "signals":[{"id":"terminal_closed","node":"$terminal","signal":"closed"}],
  "scenarios":S}
def main(out=None):
    out = Path(out) if out else Path(__file__).with_name("hbt_controls.json")
    out.write_text(json.dumps(spec, indent=1) + "\n")
    print(f"wrote {out}: {len(S)} scenarios")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
