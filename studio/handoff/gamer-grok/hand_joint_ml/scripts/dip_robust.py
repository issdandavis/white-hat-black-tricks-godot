import numpy as np
import sys
sys.path.insert(0, "/workspace/hand-joint-ml")
from angles import unit, hand_frame, FINGERS

def robust_dips(P, mirror):
    """P: 21x3 landmarks (MediaPipe order). Returns per-finger signed DIP flexion (deg),
    signed so that bending in the same direction as the PIP curl is positive, plus the 3D PIP bend."""
    P = np.array(P, float)
    if mirror: P[:, 0] *= -1
    R = hand_frame(P); Pl = P @ R
    z = np.array([0, 0, 1.0])  # palmar
    out = {}
    for f, ids in FINGERS.items():
        m, p, d, t = [Pl[i] for i in ids]
        prox, inter, dist = p - m, d - p, t - d
        up, ui, ud = unit(prox), unit(inter), unit(dist)
        pip3 = np.degrees(np.arccos(np.clip(up @ ui, -1, 1)))
        dip3 = np.degrees(np.arccos(np.clip(ui @ ud, -1, 1)))
        n_pip = np.cross(up, ui)
        # reference axis: palm-normal x proximal (the axis a pure flexion rotates about)
        n_ref = np.cross(z, up)
        if pip3 > 20 and np.linalg.norm(n_pip) > 1e-6:
            axis = unit(n_pip)
            if axis @ n_ref < 0: axis = -axis   # PIP itself bent backwards -> keep palm convention
        else:
            axis = unit(n_ref)
        s = np.sign(np.cross(ui, ud) @ axis)
        out[f] = (float(s * dip3), float(pip3))
    return out
