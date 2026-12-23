# Player Build bridge check - PASS

- ok hello lists build_* + lan_status 
- ok reset 
- ok no obs.lan in single-player 
- ok build_list_pieces ['wall', 'floor', 'ramp', 'roof', 'platform', 'doorway']
- ok build_mode on 
- ok build_place wall {"id": "p0001", "record": {"by": "agent:grok", "category": "structures", "footprint": [3.59999990463257, 0.200000002980232], "height": 3.8, "id": "p0001", "piece": "wall", "pos": [4.09999990463257, 3.
- ok overlap blocked {"code": "blocked", "message": "overlaps wall p0001"}
- ok build_place by cell + by tag {"id": "p0002", "record": {"by": "agent:tester", "category": "structures", "footprint": [4.0, 4.0], "height": 0.2, "id": "p0002", "piece": "floor", "pos": [10.0, 3.43099999427795, 10.0], "rot_y": 0.0,
- ok build_status 2 pieces {"active": true, "build_id": "playtest-20261210092045", "candidate": {}, "category": "structures", "grid_origin_y": 3.63100004196167, "kit": false, "last_error": "", "pieces": 2, "save_path": "", "sel
- ok build_remove 
- ok build_undo restores the wall {"id": "p0001", "record": {"by": "agent:grok", "category": "structures", "footprint": [3.59999990463257, 0.200000002980232], "height": 3.8, "id": "p0001", "piece": "wall", "pos": [4.09999990463257, 3.
- ok build_save writes the file {"abs_path": "/home/box/.local/share/godot/app_userdata/White Hat, Black Tricks - One-Block Slice/live_builds/pb_check.json", "count": 2, "path": "user://live_builds/pb_check.json"}
- ok lan_status off in single-player 
- ok build_mode off 
