import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run_verify as rv


def test_bindings_parse_real_slice():
    t = rv.game_bindings()
    assert {"key": "V"} in t["route_view"]          # V is taken: the POV key must not be V
    assert {"key": "C"} in t["low_cam"]
    assert {"key": "K"} in t["raw:build_mode_toggle"]
    assert any(s.get("axis") == "RX+" for s in t["cam_right"])
    assert len(t) > 30


def test_proposed_keys_free_of_hard_conflicts():
    # python mirror of CamRigInput.hard_conflicts for the default camera bindings
    t = rv.game_bindings()
    proposed = {"cam_pov_cycle": ["key:y"], "cam_shoulder_swap": ["mouse:3", "key:x"], "cam_aim": ["mouse:2", "axis:lt"],
                "cam_breath": ["key:shift", "pad:l3"]}
    ok = {"cam_breath": {"run", "dive_heavy_mod", "manual"}, "cam_aim": {"dive_parry", "raw:rmb_drag_look"},
          "cam_shoulder_swap": {"raw:build_mode_keys", "raw:photo_mode_keys"}, "cam_pov_cycle": set()}
    def sid(s):
        for k in ("key", "mouse", "pad", "axis"):
            if k in s:
                return "%s:%s" % (k, str(s[k]).lower())
    hard = []
    for a, ids in proposed.items():
        for other, specs in t.items():
            for s in specs:
                if sid(s) in ids and other not in ok[a]:
                    hard.append((a, other, sid(s)))
    assert hard == []


def test_block_parser_handles_nesting():
    assert rv._block('x := {"a": {"b": 1}} tail', "x := {") == '{"a": {"b": 1}}'
