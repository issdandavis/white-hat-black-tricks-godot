import json, math, os, subprocess, sys
import pytest
import camera_feel as cf

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------- damper
def test_damper_halflife_closes_half_the_gap():
    assert cf.damper(0.0, 1.0, 0.2, 0.2) == pytest.approx(0.5)


def test_damper_frame_rate_independent():
    a = 0.0
    for _ in range(60):
        a = cf.damper(a, 10.0, 0.15, 1 / 60)
    b = 0.0
    for _ in range(30):
        b = cf.damper(b, 10.0, 0.15, 1 / 30)
    assert a == pytest.approx(b, abs=1e-9)


def test_damper_zero_halflife_snaps():
    assert cf.damper(3.0, 7.0, 0.0, 0.01) == 7.0


# ---------------- spring
def test_spring_reaches_goal_without_overshoot_from_rest():
    x, v, prev = 0.0, 0.0, 0.0
    for _ in range(240):
        x, v = cf.spring(x, v, 1.0, 0.1, 1 / 120)
        assert x <= 1.0 + 1e-9
        assert x >= prev - 1e-12      # monotonic
        prev = x
    assert x == pytest.approx(1.0, abs=1e-4)


@pytest.mark.parametrize("fps", [30, 60, 144, 240])
def test_spring_frame_rate_independent(fps):
    ref_x, ref_v = cf.spring(0.0, 0.0, 5.0, 0.2, 0.5)
    x, v = 0.0, 0.0
    for _ in range(int(0.5 * fps)):
        x, v = cf.spring(x, v, 5.0, 0.2, 1 / fps)
    assert x == pytest.approx(ref_x, abs=1e-6)
    assert v == pytest.approx(ref_v, abs=1e-6)


def test_spring_settles_within_one_percent_after_five_halflives():
    x, v = cf.spring(0.0, 0.0, 1.0, 0.1, 0.5)
    assert abs(1.0 - x) < 0.01


def test_spring_moving_goal_lag_is_halflife_over_ln2():
    # Holden/Rowl: a critically damped spring tracking a constant-velocity goal lags by halflife / ln 2 seconds
    h, speed, dt = 0.1, 3.0, 1 / 240
    x, v, g = 0.0, 0.0, 0.0
    for _ in range(2400):
        g += speed * dt
        x, v = cf.spring(x, v, g, h, dt)
    lag_s = (g - x) / speed
    assert lag_s == pytest.approx(h / math.log(2), rel=0.02)


def test_spring_zero_halflife_snaps():
    assert cf.spring(1.0, 2.0, 3.0, 0.0, 0.1) == (3.0, 0.0)


# ---------------- angles
@pytest.mark.parametrize("a,expect", [(0.0, 0.0), (math.pi, math.pi), (-math.pi, math.pi), (3 * math.pi, math.pi),
                                      (2 * math.pi + 0.5, 0.5), (-0.5, -0.5)])
def test_wrap_angle(a, expect):
    assert cf.wrap_angle(a) == pytest.approx(expect)


def test_spring_angle_takes_short_way():
    x, v = cf.spring_angle(3.0, 0.0, -3.0, 0.1, 1 / 60)
    assert x > 3.0       # goes up past pi rather than down through 0


# ---------------- stick
def test_stick_deadzone():
    assert cf.stick_curve(0.1, 0.05, 0.15) == (0.0, 0.0)


def test_stick_full_tilt_is_one_and_keeps_direction():
    x, y = cf.stick_curve(0.0, -1.0, 0.15, 2.0)
    assert (x, y) == (pytest.approx(0.0), pytest.approx(-1.0))
    x, y = cf.stick_curve(0.7071, 0.7071, 0.15, 2.0)
    assert math.hypot(x, y) == pytest.approx(1.0, abs=1e-3)
    assert x == pytest.approx(y)


def test_stick_curve_monotonic_and_continuous_at_deadzone():
    prev = 0.0
    for i in range(1, 101):
        o = cf.stick_curve(i / 100, 0, 0.2, 1.8)[0]
        assert o >= prev
        prev = o
    assert cf.stick_curve(0.2001, 0, 0.2, 1.8)[0] < 1e-6


def test_accel_ramp():
    r = cf.AccelRamp(edge=0.9, delay=0.2, ramp=0.4, boost=2.0)
    assert r.step(1.0, 0.1) == 1.0
    assert r.step(1.0, 0.1) == pytest.approx(1.0)
    assert r.step(1.0, 0.2) == pytest.approx(1.5)
    assert r.step(1.0, 1.0) == pytest.approx(2.0)
    assert r.step(0.5, 0.1) == 1.0 and r.held == 0.0


# ---------------- fov / sensitivity
def test_mouse_degrees():
    assert cf.mouse_degrees(100, 1.0) == pytest.approx(2.2)


def test_fov_roundtrip():
    v = cf.vfov_from_hfov(90.0, 16 / 9)
    assert cf.hfov_from_vfov(v, 16 / 9) == pytest.approx(90.0)
    assert v == pytest.approx(58.7155, abs=1e-3)


def test_magnification():
    assert cf.fov_for_magnification(70.0, 1.0) == pytest.approx(70.0)
    z = cf.fov_for_magnification(70.0, 4.0)
    assert math.tan(math.radians(70) / 2) / math.tan(math.radians(z) / 2) == pytest.approx(4.0)


def test_zoom_sensitivity_scale():
    assert cf.zoom_sensitivity_scale(70.0, 70.0) == pytest.approx(1.0)
    z = cf.fov_for_magnification(70.0, 2.0)
    assert cf.zoom_sensitivity_scale(70.0, z) == pytest.approx(0.5)


# ---------------- heart / breath / sway
def test_heart_rises_and_settles():
    h = cf.Heart()
    for _ in range(100):
        h.step(1.0, 0.05)
    assert h.value > 0.9
    for _ in range(400):
        h.step(0.0, 0.05)
    assert h.value == 0.0


def test_breath_hold_steadies_then_forces_exhale():
    b = cf.Breath(hold_s=2.0, recover_s=2.0, penalty_s=1.0)
    assert b.step(True, 0.0, 0.1) == 0.12
    for _ in range(25):
        s = b.step(True, 0.0, 0.1)
    assert not b.holding and s == 1.6           # ran out of air -> gasp penalty
    for _ in range(10):
        b.step(True, 0.0, 0.1)
    assert b.penalty == 0.0
    assert b.step(False, 0.0, 0.1) == 1.0


def test_breath_drains_faster_with_heart():
    calm, racing = cf.Breath(), cf.Breath()
    for _ in range(10):
        calm.step(True, 0.0, 0.1)
        racing.step(True, 1.0, 0.1)
    assert racing.air < calm.air


def test_sway_scales_with_heart_and_steady():
    peak = lambda hr, st: max(abs(cf.sway(t / 100, hr, st)[0]) for t in range(400))
    assert peak(1.0, 1.0) > 2.5 * peak(0.0, 1.0)
    assert peak(0.0, 0.12) < 0.2 * peak(0.0, 1.0)


def test_head_bob_zero_at_footfall_phase_zero():
    assert cf.head_bob(0.0) == (0.0, -0.0)
    assert cf.head_bob(0.5)[1] == pytest.approx(-0.035)


def test_look_ahead_clamped():
    assert cf.look_ahead(2.0, 0.0, 0.25, 1.2) == (0.5, 0.0)
    lx, lz = cf.look_ahead(30.0, 40.0, 0.25, 1.2)
    assert math.hypot(lx, lz) == pytest.approx(1.2)


def test_shoulder_clearance():
    assert cf.shoulder_clearance(0.6, None) == 0.6
    assert cf.shoulder_clearance(-0.6, 0.5, 0.2) == pytest.approx(-0.3)
    assert cf.shoulder_clearance(0.6, 0.1, 0.2) == 0.0


def test_settle_time_matches_closed_form():
    t = cf.settle_time(0.1, 0.01)
    x, _ = cf.spring(0.0, 0.0, 1.0, 0.1, t)
    assert 1.0 - x == pytest.approx(0.01, rel=1e-3)


# ---------------- vectors + CLI
def test_vectors_file_in_sync():
    path = os.path.join(HERE, "vectors.json")
    assert os.path.exists(path), "run: python3 camera_feel.py vectors --out vectors.json"
    with open(path) as f:
        assert json.load(f) == json.loads(json.dumps(cf.vectors()))


def _cli(*a):
    return subprocess.run([sys.executable, os.path.join(HERE, "camera_feel.py")] + list(a), capture_output=True, text=True)


def test_cli_curve_json():
    r = _cli("curve", "--json")
    assert r.returncode == 0 and json.loads(r.stdout)[-1]["out"] == 1.0


def test_cli_bad_input_exit_2():
    assert _cli("curve", "--deadzone", "0.95").returncode == 2
    assert _cli("settle", "--halflife", "-1").returncode == 2
    assert _cli("nope").returncode == 2
    assert _cli().returncode == 2


def test_cli_settle():
    r = _cli("settle", "--halflife", "0.12")
    assert r.returncode == 0 and "1.0 % left" in r.stdout
