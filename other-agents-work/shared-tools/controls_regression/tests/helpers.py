"""Synthetic scripts/traces so the whole judge pipeline is testable without Godot."""
import math

HZ = 60


def spec(scenarios=None, **kw):
    s = {"format": "controls-regression/1", "name": "demo", "physics_hz": HZ, "seed": 7,
         "probes": {"pos": {"node": "$player", "expr": "global_position"},
                    "vel": {"node": "$player", "expr": "velocity"},
                    "yaw": {"node": "$player", "expr": "yaw"},
                    "cam": {"node": "$player", "expr": "camera.global_position"},
                    "gait": {"node": "$player", "expr": "gait"},
                    "open": {"node": ".", "expr": "terminal.is_open"}},
         "scenarios": scenarios or [walk_scenario()]}
    s.update(kw)
    return s


def walk_scenario(sid="walk", speed_target=1.5, **kw):
    sc = {"id": sid, "control": "walk", "duration": 2.0,
          "timeline": [{"t": 0.0, "op": "key", "key": "D", "pressed": True},
                       {"t": 1.5, "op": "key", "key": "D", "pressed": False}],
          "metrics": {"plateau": {"fn": "mean_hspeed", "probe": "vel", "t0": 0.5, "t1": 1.5, "track": True},
                      "dot": {"fn": "heading_dot", "probe": "pos", "dir": [1, 0]}},
          "asserts": [{"metric": "plateau", "op": "approx", "value": speed_target, "tol": 0.1},
                      {"metric": "dot", "op": "ge", "value": 0.99}]}
    sc.update(kw)
    return sc


def samples(speed=1.5, dur=2.0, hz=HZ, yaw=0.0, direction=(1.0, 0.0), start=(0.0, 0.0, 0.0), accel_t=0.2):
    out = []
    x, z = start[0], start[2]
    for k in range(int(dur * hz) + 1):
        t = k / hz
        v = speed * min(1.0, t / accel_t) if t <= 1.5 else 0.0
        out.append({"k": k, "t": round(t, 6), "pos": [x, 0.0, z], "vel": [v * direction[0], 0.0, v * direction[1]],
                    "yaw": yaw, "cam": [x - math.sin(yaw) * -4.0, 2.0, z + math.cos(yaw) * 4.0], "gait": "walk", "open": False})
        x += v * direction[0] / hz
        z += v * direction[1] / hz
    return out


def trace(scen=None, errors=None, completed=True, bindings=None):
    return {"format": "controls-trace/1", "name": "demo", "physics_hz": HZ, "seed": 7, "godot": "4.7.2-test",
            "errors": errors or [], "bindings": bindings or {}, "completed": completed,
            "scenarios": scen if scen is not None else {"walk": {"ticks": 120, "samples": samples(), "signals": []}}}
