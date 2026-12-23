# Find when the pasted run blows up, and whether dt or the anisotropic kernel is the cause.
import numpy as np, warnings
from scipy.ndimage import convolve
warnings.filterwarnings("ignore")

def run(steps=600, dt=1.0, kz=1.4, kxy=1.0, k=0.060, F=0.035, clamp=True, track=False):
    NZ, NY, NX = 80, 64, 64
    Du, Dv = 0.16, 0.08
    kernel = np.zeros((3, 3, 3), dtype=np.float32)
    kernel[1, 1, 1] = -(2*kz + 4*kxy)
    kernel[0, 1, 1] = kernel[2, 1, 1] = kz
    kernel[1, 0, 1] = kernel[1, 2, 1] = kxy
    kernel[1, 1, 0] = kernel[1, 1, 2] = kxy
    z, y, x = np.ogrid[:NZ, :NY, :NX]
    radius = np.sqrt((y - 32.0)**2 + (x - 32.0)**2)
    bone_mask = np.broadcast_to(radius <= 28.0, (NZ, NY, NX)).copy()
    cortical_shell = np.broadcast_to(radius > 22.0, (NZ, NY, NX)) & bone_mask
    rng = np.random.default_rng(42)
    U = np.ones((NZ, NY, NX), dtype=np.float32); V = np.zeros_like(U)
    seed = (radius <= 22.0) & (rng.random((NZ, NY, NX)) < 0.08)
    V[seed] = 0.5; U[seed] = 0.5
    interior = bone_mask & ~cortical_shell
    blow = None; hist = []
    for step in range(steps):
        Lu = convolve(U, kernel, mode='nearest'); Lv = convolve(V, kernel, mode='nearest')
        uvv = U * V * V
        U += dt * (Du * Lu - uvv + F * (1.0 - U))
        V += dt * (Dv * Lv + uvv - (F + k) * V)
        if clamp:
            V[cortical_shell] = 0.85
        V[~bone_mask] = 0.0; U[~bone_mask] = 1.0
        if blow is None and not np.isfinite(V[interior]).all():
            blow = step
        if track and (step % 50 == 0 or step < 20):
            fin = V[interior][np.isfinite(V[interior])]
            hist.append((step, float(np.abs(U[interior][np.isfinite(U[interior])]).max()) if np.isfinite(U[interior]).any() else np.nan,
                         float(fin.max()) if fin.size else np.nan, float(fin.min()) if fin.size else np.nan))
        if blow is not None and step > blow + 2 and not track:
            break
    b = (V > 0.25)
    return dict(blow=blow, interior_bone=float(b[interior].mean()), shell_bone=float(b[cortical_shell].mean()),
                porosity_script=float(1 - b[bone_mask].mean()), hist=hist)

if __name__ == "__main__":
    print("kernel sum", -6.8 + 2*1.4 + 4*1.0)
    print("most negative eigenvalue (checkerboard) -6.8-2.8-4 =", -13.6, " Du*13.6 =", 0.16*13.6, "(explicit Euler stable if < 2)")
    print("isotropic 7-pt: -6-6=-12, Du*12 =", 1.92)
    r = run(track=True); print("as pasted (dt=1, kz=1.4): blow at step", r["blow"], "interior bone", r["interior_bone"])
    for h in r["hist"]: print("  step %4d max|U| %.3g  V max %.3g min %.3g" % h)
    for dt in [0.5, 0.25, 0.1]:
        r = run(dt=dt); print(f"dt={dt}: blow {r['blow']} interior bone {r['interior_bone']:.4f}")
    r = run(kz=1.0); print("isotropic kernel kz=1 centre -6, dt=1: blow", r["blow"], "interior bone", round(r["interior_bone"],4))
