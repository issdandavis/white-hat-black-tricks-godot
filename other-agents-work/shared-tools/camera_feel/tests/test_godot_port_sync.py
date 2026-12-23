"""The Godot port is canonical here (godot/cam_math.gd); the camera_rig addon carries an identical copy and its own
copy of the golden vectors. These tests fail loudly if either drifts (skip when the game folder isn't on this box)."""
import filecmp, os, re
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RIG = "/workspace/college-hacker-game/tools/camera_rig_godot"


@pytest.mark.skipif(not os.path.isdir(RIG), reason="camera_rig addon not on this box")
def test_addon_cam_math_identical():
    assert filecmp.cmp(os.path.join(HERE, "godot", "cam_math.gd"), os.path.join(RIG, "addon", "camera_rig", "cam_math.gd"), shallow=False)


@pytest.mark.skipif(not os.path.isdir(RIG), reason="camera_rig addon not on this box")
def test_addon_vectors_identical():
    assert filecmp.cmp(os.path.join(HERE, "vectors.json"), os.path.join(RIG, "tests", "vectors.json"), shallow=False)


def test_godot_port_has_every_python_function():
    gd = open(os.path.join(HERE, "godot", "cam_math.gd")).read()
    funcs = set(re.findall(r"static func (\w+)", gd))
    for name in ["halflife_to_damping", "damper", "spring", "wrap_angle", "spring_angle", "stick_curve", "accel_ramp",
                 "mouse_degrees", "zoom_sensitivity_scale", "vfov_from_hfov", "hfov_from_vfov", "fov_for_magnification",
                 "heart_step", "breath_step", "sway", "head_bob", "look_ahead", "shoulder_clearance"]:
        assert name in funcs, name
