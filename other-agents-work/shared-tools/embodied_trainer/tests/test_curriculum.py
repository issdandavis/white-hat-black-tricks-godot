import numpy as np

from curriculum import ORDER, STAGES, Tracker

NAMES = ["com_x", "com_y", "com_z", "com_vx", "com_vy", "com_vz", "head_y", "pelvis_y", "chest_up", "spine_up", "energy_step",
         "energy_total", "fallen", "trunk_contact", "n_support", "max_limit_violation"]
IX = {k: i for i, k in enumerate(NAMES)}


def ex(n=3, **kw):
    e = np.zeros((n, len(NAMES)))
    for k, v in kw.items():
        e[:, IX[k]] = v
    return e


def test_order_is_the_curriculum():
    assert ORDER == ["roll", "crawl", "stand", "walk"]
    assert STAGES["crawl"].pose == "quadruped" and STAGES["roll"].pose == "supine"


def test_roll_rewards_ending_face_down():
    s = STAGES["roll"]
    tr = Tracker(s, NAMES, ex(chest_up=1.0), 10)
    for k in range(10):
        tr.step(ex(chest_up=np.array([1.0, 0.0, -1.0])))
    R, st = tr.returns(s.seconds)
    assert R[2] > R[1] > R[0]
    assert list(st["rolled"]) == [False, False, True]


def test_crawl_rewards_progress_and_punishes_flip_and_drift():
    s = STAGES["crawl"]
    tr = Tracker(s, NAMES, ex(chest_up=-1.0), 4)
    for k in range(4):
        z = np.array([0.0, 0.3, 0.3]) * (k + 1)
        chest = np.array([-1.0, -1.0, 0.9 if k >= 2 else -1.0])   # body 2 flips onto its back at step 3
        tr.step(ex(com_z=z, chest_up=chest, n_support=4))
    R, st = tr.returns(s.seconds)
    assert st["fell"].tolist() == [False, False, True]
    assert abs(st["progress_m"][1] - 1.2) < 1e-9
    assert abs(st["progress_m"][2] - 0.6) < 1e-9          # progress frozen at the flip
    assert R[1] > R[0] > R[2]
    tr2 = Tracker(s, NAMES, ex(chest_up=-1.0), 1)
    tr2.step(ex(com_z=1.0, com_x=np.array([0.0, 0.5, 2.0]), chest_up=-1.0))
    R2, _ = tr2.returns(s.seconds)
    assert R2[0] > R2[1] > R2[2]


def test_crawl_prefers_trunk_off_ground():
    s = STAGES["crawl"]
    tr = Tracker(s, NAMES, ex(n=2, chest_up=-1.0), 3)
    for k in range(3):
        tr.step(ex(n=2, chest_up=-1.0, trunk_contact=np.array([0.0, 1.0]), n_support=4))
    R, st = tr.returns(s.seconds)
    assert R[0] > R[1] and st["clear_frac"].tolist() == [1.0, 0.0]


def test_stand_terminates_on_fall_and_walk_needs_progress():
    s = STAGES["stand"]
    tr = Tracker(s, NAMES, ex(n=2, head_y=1.65, spine_up=1.0), 5)
    alive = None
    for k in range(5):
        alive = tr.step(ex(n=2, head_y=np.array([1.6, 1.6 if k < 1 else 0.3]), spine_up=1.0))
    R, st = tr.returns(s.seconds)
    assert alive.tolist() == [True, False] and R[0] > R[1] and st["fell"].tolist() == [False, True]
    w = STAGES["walk"]
    tr = Tracker(w, NAMES, ex(n=2, head_y=1.65, spine_up=1.0), 2)
    for k in range(2):
        tr.step(ex(n=2, head_y=1.6, spine_up=1.0, com_z=np.array([0.0, 0.5 * (k + 1)])))
    R, _ = tr.returns(w.seconds)
    assert R[1] > R[0]


def test_energy_is_penalised():
    s = STAGES["roll"]
    tr = Tracker(s, NAMES, ex(n=2), 1)
    tr.step(ex(n=2, energy_total=np.array([0.0, 1e6])))
    R, _ = tr.returns(s.seconds)
    assert R[0] > R[1]
