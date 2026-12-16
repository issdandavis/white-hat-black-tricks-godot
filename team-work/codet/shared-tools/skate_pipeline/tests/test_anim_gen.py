import json
import math
import os
import re

import pytest

from skatepipe import anim_gen, runner


def _res(text):
    d = anim_gen.parse_tres(text)
    assert d["header"] and len(d["resources"]) == 1
    r = d["resources"][0]
    props = {k: v.strip('"') for k, v in r["props"].items()}
    tracks = {}
    for i, tr in r["tracks"].items():
        t = dict(tr)
        t["type"] = t["type"].strip('"')
        m = re.match(r'NodePath\("(.*)"\)', t["path"])
        t["path"] = m.group(1)
        tracks[i] = t
    return {"props": props, "tracks": tracks}


@pytest.fixture(scope="module")
def family_runs(mini_runs):
    want = {"grind": ["grind_50"], "grind_board": ["grind_board"], "gap_kickflip": ["kickflip", "stair_gap", "ollie"],
            "manual": ["manual"], "drop_ollie": ["ollie"], "curb_hop": ["curb_hop"], "bail": ["bail_forced"], "stairs_roll": ["stair_roll"]}
    out = {}
    for fam, mans in want.items():
        for man in mans:
            hit = next((t for sp, r, t in mini_runs if sp.maneuver == man and runner.expected_outcome(r)), None)
            if hit is not None:
                out[fam] = hit
                break
        assert fam in out, fam
    out["cruise"] = out["stairs_roll"]
    return out


@pytest.fixture(scope="module")
def exported(tmp_path_factory, family_runs, mini):
    clips = anim_gen.template_clips(family_runs)
    w = mini[2]["harbor_end"]
    fit = {}
    for fam in ("grind", "gap_kickflip", "manual"):
        c = anim_gen.signature_clip("sig_" + fam, family_runs[fam], {"run": fam})
        fit[c.name] = anim_gen.fit_check(c, family_runs[fam], w, w.stairs_info)
        clips.append(c)
    out = tmp_path_factory.mktemp("anim")
    man = anim_gen.export(clips, str(out), fit)
    return out, man, family_runs


def test_all_26_starter_clips(exported):
    out, man, _ = exported
    names = [c["name"] for c in man["clips"]]
    for n in anim_gen.STARTER_CLIPS:
        assert n in names, n
    assert len(anim_gen.STARTER_CLIPS) == 26


def test_fmt_never_scientific():
    for v in (1e-9, -1e-12, 1.23456789, 1e6, -0.0, 0.000004):
        s = anim_gen.fmt(v)
        assert "e" not in s.lower() and s != "-0"


def test_tres_parses_and_tracks_are_well_formed(exported):
    out, man, _ = exported
    for c in man["clips"]:
        text = open(os.path.join(out, "clips", c["name"] + ".tres")).read()
        assert text.startswith('[gd_resource type="Animation" format=3]')
        d = _res(text)
        assert d["props"]["resource_name"] == c["name"]
        assert float(d["props"]["length"]) == pytest.approx(c["length"], abs=1e-5)
        assert sorted(d["tracks"]) == list(range(len(d["tracks"])))
        for i, tr in d["tracks"].items():
            assert tr["type"] in ("position_3d", "rotation_3d", "value", "method")
            if tr["type"] in ("position_3d", "rotation_3d"):
                stride = 5 if tr["type"] == "position_3d" else 6
                vals = anim_gen.packed_floats(tr["keys"])
                assert len(vals) % stride == 0 and vals
                times = vals[::stride]
                assert times == sorted(times) and len(set(times)) == len(times)
                assert times[0] == 0.0 and times[-1] <= c["length"] + 1e-5
                if tr["type"] == "rotation_3d":
                    for k in range(0, len(vals), 6):
                        q = vals[k + 2:k + 6]
                        assert math.isclose(math.sqrt(sum(x * x for x in q)), 1.0, abs_tol=2e-4)


def test_track_paths_match_rig_convention(exported):
    out, man, _ = exported
    paths = set()
    for c in man["clips"]:
        d = _res(open(os.path.join(out, "clips", c["name"] + ".tres")).read())
        paths |= {tr["path"] for tr in d["tracks"].values()}
    allowed = set(anim_gen.TRACK_PATHS["node"].values()) | {".:ik_weight", ".:balance"}
    assert paths <= allowed, paths - allowed
    assert "RootMotion/Board" in paths and "RootMotion" in paths


def test_method_track_times_unique(exported):
    out, man, _ = exported
    for c in man["clips"]:
        times = [t for t, _ in c["events"]]
        assert len(times) == len(set(times)), c["name"]
        assert all(0 <= t <= c["length"] + 1e-9 for t in times)


def test_loop_clips_are_seamless(exported):
    out, man, _ = exported
    for c in man["clips"]:
        if c["loop"]:
            e = c["expected"]
            assert e[0]["board_pos"] == pytest.approx(e[-1]["board_pos"], abs=1e-4), c["name"]
            dot = abs(sum(a * b for a, b in zip(e[0]["board_quat"], e[-1]["board_quat"])))
            assert dot > 0.9999, c["name"]


def test_library_structure(exported):
    out, man, _ = exported
    for fn, board_path in (("skate_gen.tres", "RootMotion/Board"), ("skate_gen_bone.tres", "RootMotion/Skeleton3D:prop_board")):
        text = open(os.path.join(out, fn)).read()
        assert text.startswith('[gd_resource type="AnimationLibrary" format=3]')
        assert "load_steps" not in text.split("\n", 1)[0] and "uid=" not in text.split("\n", 1)[0]
        subs = re.findall(r'\[sub_resource type="Animation" id="([^"]+)"\]', text)
        assert len(subs) == len(man["clips"])
        assert "_data = {" in text
        for c in man["clips"]:
            assert '&"%s": SubResource("Animation_%s")' % (c["name"], c["name"]) in text
        assert 'NodePath("%s")' % board_path in text


def test_export_is_byte_deterministic(tmp_path, family_runs):
    a = tmp_path / "a"
    b = tmp_path / "b"
    anim_gen.export(anim_gen.template_clips(family_runs), str(a))
    anim_gen.export(anim_gen.template_clips(family_runs), str(b))
    for root, _, files in os.walk(a):
        for f in files:
            pa = os.path.join(root, f)
            pb = pa.replace(str(a), str(b))
            assert open(pa, "rb").read() == open(pb, "rb").read(), f


def test_signature_fit_check_green(exported):
    out, man, _ = exported
    sig = [c for c in man["clips"] if c["family"] == "signature"]
    assert sig
    for c in sig:
        fc = c["fit_check"]
        assert fc["checked"] and fc["clip_violations"] == 0 and fc["foot_socket_violations"] == 0 and fc["timing_max_ticks"] <= 2, (c["name"], fc)


def test_flip_levels_before_landing(exported):
    out, man, _ = exported
    kf = next(c for c in man["clips"] if c["name"] == "kickflip")
    assert kf["meta"]["level_before_land_s"] > 0.0
    assert 0.25 <= kf["meta"]["flip_duration"] <= 0.30


def test_contacts_json(exported):
    out, man, _ = exported
    d = json.load(open(os.path.join(out, "contacts", "ollie_pop.contacts.json")))
    fr = d["frames"][0]
    for k in ("FootSocket_L", "FootSocket_R", "wheels", "pelvis_y", "ik_weight", "knee_poles", "ball_of_foot"):
        assert k in fr
    assert len(fr["wheels"]) == 4
