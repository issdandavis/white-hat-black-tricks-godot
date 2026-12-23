# LAN multiplayer check - PASS

36 checks, 0 failed, 18.7 s wall. Godot logs: logs/agent_runs/lan/

- ok reset host 
- ok reset client_a 
- ok reset client_b 
- ok 3 peers connected (counts + 2 avatars each) 0.0s
- ok names match on every peer {"host": ["client_a", "client_b", "gamer_grok"], "client_a": ["client_a", "client_b", "gamer_grok"], "client_b": ["client_a", "client_b", "gamer_grok"]}
- ok roles/ids 
- ok --bot-color honoured + slug colour deterministic 
- ok obs.lan present in normal observations 
- ok client_a low move {'frames': 90, 'pos': [-3.982, 3.501, -10.726], 'speed': 1.5, 'terminal_open': False}
- ok host + client_b see client_a's new pos/yaw a=[-3.982, 3.501, -10.726] yaw=0.9 seen={"host": {"pos": [-3.982, 3.501, -10.726], "yaw": 0.9, "anim": "walk", "dist": 0.0}, "client_b": {"pos": [-3.982, 3.501, -10.726], "yaw": 0.9, "anim": "walk", "dist": 0.0}} (0.0s)
- ok client_a build_place wall {"id": "p0001", "lan": {"authority": "host", "req": 1}, "lan_pieces": 1, "record": {"by": "agent:client_a", "category": "structures", "footprint": [3.59999990463257, 0.200000002980232], "height": 3.8, "id": "p0001", "piece": "wall", "pos": [3.90000009536743, 3.50099992752075, -10.0], "rot_y": 270.0,
- ok wall replicated to all 3 (id/piece/pos/rot/by) [('p0001', 'wall', (3.9, 3.501, -10.0), 270.0, 'agent:client_a')] (0.0s)
- ok client_b build_place floor {"id": "p0002", "lan": {"authority": "host", "req": 1}, "lan_pieces": 2, "record": {"by": "agent:client_b", "category": "structures", "footprint": [4.0, 4.0], "height": 0.2, "id": "p0002", "piece": "floor", "pos": [-14.0, 3.30100011825562, -2.0], "rot_y": 90.0, "solid": true, "t_ms": 10871, "wb_asse
- ok 2 pieces in sync on all 3 [('p0001', 'wall', (3.9, 3.501, -10.0), 270.0, 'agent:client_a'), ('p0002', 'floor', (-14.0, 3.301, -2.0), 90.0, 'agent:client_b')]
- ok overlapping place is blocked {"code": "blocked", "message": "overlaps wall p0001"}
- ok client_a undo -> its wall removed {"by": "undo", "id": "p0001", "lan": {"authority": "host", "req": 2}, "lan_pieces": 1, "record": {"by": "agent:client_a", "category": "structures", "footprint": [3.59999990463257, 0.200000002980232], 
- ok after undo: only B's floor, all 3 in sync [('p0002', 'floor', (-14.0, 3.301, -2.0), 90.0, 'agent:client_b')]
- ok client_a removes client_b's floor {"by": "agent:client_a", "id": "p0002", "lan": {"authority": "host", "req": 3}, "lan_pieces": 0, "record": {"by": "agent:client_b", "category": "structures", "footprint": [4.0, 4.0], "height": 0.2, "i
- ok after remove: 0 pieces on all 3 [[], [], []]
- ok client_a undo of the remove -> floor back {"id": "p0002", "lan": {"authority": "host", "req": 4}, "lan_pieces": 1, "record": {"by": "agent:client_b", "category": "structures", "footprint": [4.0, 4.0], "height": 0.2, "id": "p0002", "piece": "f
- ok floor restored with the same id + by tag on all 3 [('p0002', 'floor', (-14.0, 3.301, -2.0), 90.0, 'agent:client_b')]
- ok host build_place ramp {"id": "p0003", "lan_pieces": 2, "record": {"by": "agent:gamer_grok", "category": "structures", "footprint": [3.59999990463257, 3.59999990463257], "height": 3.8, "id": "p0003", "piece": "ramp", "pos":
- ok client_b undo is per-peer (undoes B's own floor place, not A's ops) {"by": "undo", "id": "p0002", "lan": {"authority": "host", "req": 2}, "lan_pieces": 1, "record": {"by": "agent:client_b", "category": "structures", "footprint": [4.0, 4.0], "height": 0.2, "id": "p0002
- ok client_a build_place roof {"id": "p0004", "lan": {"authority": "host", "req": 5}, "lan_pieces": 2, "record": {"by": "agent:client_a", "category": "structures", "footprint": [4.0, 4.0], "height": 1.8, "id": "p0004", "piece": "r
- ok ramp(host) + roof(A) in sync on all 3 [('p0003', 'ramp', (2.0, 3.501, -18.0), 180.0, 'agent:gamer_grok'), ('p0004', 'roof', (-14.0, 3.301, -18.0), 0.0, 'agent:client_a')]
- ok client_b leave: roster + avatar removed on host and client_a 0.3s
- ok reset late_bot 
- ok late_bot connected (3 peers) 0.0s
- ok late joiner snapshot == host build (2 pieces, same records) [('p0003', 'ramp', (2.0, 3.501, -18.0), 180.0, 'agent:gamer_grok'), ('p0004', 'roof', (-14.0, 3.301, -18.0), 0.0, 'agent:client_a')]
- ok build_save from client_a written by host /home/box/.local/share/godot/app_userdata/White Hat, Black Tricks - One-Block Slice/live_builds/lan_check.json count=2
- ok late_bot build_place {"id": "p0005", "lan": {"authority": "host", "req": 1}, "lan_pieces": 3, "record": {"by": "agent:late_bot", "category": "structures", "footprint": [3.59999990463257, 0.200000002980232], "height": 3.8,
- ok 3 pieces in sync on host, client_a, late_bot [('p0003', 'ramp', (2.0, 3.501, -18.0), 180.0, 'agent:gamer_grok'), ('p0004', 'roof', (-14.0, 3.301, -18.0), 0.0, 'agent:client_a'), ('p0005', 'wall', (10.0, 3.501, 4.1), 0.0, 'agent:late_bot')]
- ok host reset mid-session 
- ok client_a reset mid-session 
- ok after host + client resets: same 3 pieces on all peers [('p0003', 'ramp', (2.0, 3.501, -18.0), 180.0, 'agent:gamer_grok'), ('p0004', 'roof', (-14.0, 3.301, -18.0), 0.0, 'agent:client_a'), ('p0005', 'wall', (10.0, 3.501, 4.1), 0.0, 'agent:late_bot')]
- ok after resets: 3 peers + 2 avatars each 0.0s
