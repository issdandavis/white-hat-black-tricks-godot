"""Plots + stage renders + sequence for the growth prototype. usage: growth_viz.py (reads out_normal, out_disuse)"""
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Wedge, FancyBboxPatch
import os
os.makedirs('renders', exist_ok=True)
N = np.load('out_normal/growth_history.npz'); D = np.load('out_disuse/growth_history.npz')
names = list(N['names']); joints = list(N['joints']); age = N['age']
SHOW = ['thigh_L', 'shank_L', 'upperarm_L', 'forearm_L', 'finger2_L', 'spine_mid']

# ---------------- plots
fig, ax = plt.subplots(2, 3, figsize=(16, 9))
for b in SHOW:
    i = names.index(b)
    ax[0, 0].plot(age, N['radius'][:, i] * 2000, label=b); ax[0, 0].plot(age, D['radius'][:, i] * 2000, '--', color=ax[0, 0].lines[-1].get_color())
    ax[0, 1].plot(age, N['cortical'][:, i] * 1000, label=b); ax[0, 1].plot(age, D['cortical'][:, i] * 1000, '--', color=ax[0, 1].lines[-1].get_color())
    ax[0, 2].plot(age, N['strain_peak'][:, i], label=b); ax[0, 2].plot(age, D['strain_peak'][:, i], '--', color=ax[0, 2].lines[-1].get_color())
ax[0, 0].set_title('Outer diameter (mm)  solid=normal, dashed=disuse'); ax[0, 0].legend(fontsize=8)
ax[0, 1].set_title('Cortical thickness (mm)')
ax[0, 2].set_title('Peak daily bone strain (microstrain)'); ax[0, 2].set_yscale('log')
for y, t, c in [(100, 'disuse <100', 'tab:blue'), (1000, 'modelling >1000', 'tab:orange'), (1500, '1500', 'tab:red')]:
    ax[0, 2].axhline(y, color=c, lw=0.8, ls=':'); ax[0, 2].text(-0.5, y * 1.05, t, fontsize=7, color=c)
JS = ['finger1_L->finger2_L', 'hand_L->finger1_L', 'thigh_L->shank_L', 'forearm_L->hand_L', 'upperarm_L->forearm_L']
for jn in JS:
    j = joints.index(jn)
    ax[1, 0].plot(age, N['rom'][:, j], label=jn); ax[1, 0].plot(age, D['rom'][:, j], '--', color=ax[1, 0].lines[-1].get_color())
    ax[1, 1].plot(age, N['congruence'][:, j], label=jn); ax[1, 1].plot(age, D['congruence'][:, j], '--', color=ax[1, 1].lines[-1].get_color())
    ax[1, 2].plot(age, N['cartilage'][:, j], label=jn); ax[1, 2].plot(age, D['cartilage'][:, j], '--', color=ax[1, 2].lines[-1].get_color())
ax[1, 0].set_title('Joint range of motion (deg), from the motion actually used'); ax[1, 0].legend(fontsize=7)
ax[1, 1].set_title('Joint congruence (0 loose .. 1 fitted), driven by cyclic loading')
ax[1, 2].set_title('Cartilage fraction of the joint end (ossifies with maturity + load)')
for a in ax.flat: a.set_xlabel('age (years)'); a.grid(alpha=0.3)
fig.suptitle('Baby-to-adult growth prototype: Frost mechanostat + joint mechanobiology (2D skeleton, 28 bones, 27 joints)')
fig.tight_layout(); fig.savefig('renders/growth_plots.png', dpi=110); plt.close(fig)

# ---------------- skeleton drawing (frontal view, arms out sideways so fingers are visible)
PARENT = {}
for jn in joints:
    p, c = jn.split('->'); PARENT[c] = p
DIR = {'pelvis': (0, 1), 'spine_low': (0, 1), 'spine_mid': (0, 1), 'spine_up': (0, 1), 'neck': (0, 1), 'head': (0, 1)}
for s, sg in (('L', -1), ('R', 1)):
    DIR.update({f'upperarm_{s}': (sg, 0), f'forearm_{s}': (sg, 0), f'hand_{s}': (sg, 0),
                f'finger1_{s}': (sg, 0), f'finger2_{s}': (sg, 0), f'finger3_{s}': (sg, 0),
                f'thumb1_{s}': (sg * 0.7, -0.7), f'thumb2_{s}': (sg * 0.7, -0.7),
                f'thigh_{s}': (0, -1), f'shank_{s}': (0, -1), f'foot_{s}': (sg * 0.85, -0.5)})
START = {'pelvis': np.array([0.0, 0.0])}

def layout(L):
    P = {'pelvis': START['pelvis']}; E = {}
    order = ['pelvis'] + [c for c in PARENT]
    # topological: parents first
    done = set()
    def solve(n):
        if n in E: return
        if n != 'pelvis':
            solve(PARENT[n])
            P[n] = E[PARENT[n]].copy()
            if n.startswith('upperarm'): P[n] = P[n] + np.array([np.sign(DIR[n][0]) * 0.035 * L[names.index('spine_up')] / 0.12, 0])
            if n.startswith('thigh'): P[n] = P[n] + np.array([np.sign(DIR.get(n.replace('thigh', 'foot'), (1, 0))[0]) * 0.05, 0])
        d = np.array(DIR[n], float); d /= np.linalg.norm(d)
        E[n] = P[n] + d * L[names.index(n)]
    for n in names: solve(n)
    return P, E

def draw_skel(axd, data, k, title, scale_bar=True):
    L = data['length'][k]; R = data['radius'][k]; c = data['cortical'][k]
    P, E = layout(L)
    for n in names:
        i = names.index(n); col = plt.cm.bone(0.35 + 0.4 * c[i] / max(R[i], 1e-6))
        axd.plot([P[n][0], E[n][0]], [P[n][1], E[n][1]], lw=max(R[i] * 2 * 900, 1.2), color='#d9c9a3', solid_capstyle='round', zorder=2)
        # marrow canal line
        axd.plot([P[n][0], E[n][0]], [P[n][1], E[n][1]], lw=max((R[i] - c[i]) * 2 * 900, 0.3), color='#7a5a3a', solid_capstyle='round', zorder=3)
    for j, jn in enumerate(joints):
        p, ch = jn.split('->')
        jr = data['joint_radius'][k][j]; cart = data['cartilage'][k][j]
        axd.add_patch(Circle(P[ch], jr, fc=(0.55, 0.8, 0.95, 0.25 + 0.6 * cart), ec=(0.2, 0.4, 0.7), lw=0.6, zorder=4))
    axd.set_aspect('equal'); axd.set_xlim(-0.95, 0.95); axd.set_ylim(-0.95, 0.75); axd.axis('off'); axd.set_title(title, fontsize=10)

STAGES = [-0.5, 0.0, 0.75, 1.5, 4.0, 8.0, 13.0, 18.0]
LABEL = {-0.5: 'fetus ~5 mo', 0.0: 'newborn', 0.75: 'crawling ~9 mo', 1.5: 'walking toddler', 4.0: '4 y', 8.0: '8 y', 13.0: '13 y', 18.0: '18 y adult'}
def stage_sheet(data, tag):
    fig, axs = plt.subplots(1, len(STAGES), figsize=(3 * len(STAGES), 5.4))
    for a, s in zip(axs, STAGES):
        k = int(np.argmin(abs(age - s))); draw_skel(a, data, k, f"{LABEL[s]}\n{data['mass'][k]:.1f} kg")
    fig.suptitle(f'Growth stages ({tag}): bone thickness from loading history, blue = cartilage joint ends')
    fig.tight_layout(); fig.savefig(f'renders/growth_stages_{tag}.png', dpi=110); plt.close(fig)
stage_sheet(N, 'normal'); stage_sheet(D, 'disuse')

# normal vs disuse side by side at 4 stages
fig, axs = plt.subplots(2, 4, figsize=(16, 11))
for col, s in enumerate([0.0, 3.0, 8.0, 18.0]):
    k = int(np.argmin(abs(age - s)))
    draw_skel(axs[0, col], N, k, f'normal, {s:g} y'); draw_skel(axs[1, col], D, k, f'disuse after birth, {s:g} y')
fig.suptitle('Normal activity vs disuse (no weight bearing / movement after birth)')
fig.tight_layout(); fig.savefig('renders/growth_normal_vs_disuse.png', dpi=100); plt.close(fig)

# cross-section of thigh + PIP finger joint inset over stages
fig, axs = plt.subplots(2, len(STAGES), figsize=(2.4 * len(STAGES), 5.2))
for col, s in enumerate(STAGES):
    k = int(np.argmin(abs(age - s)))
    for row, (data, tag) in enumerate(((N, 'normal'), (D, 'disuse'))):
        i = names.index('thigh_L'); a = axs[row, col]
        R = data['radius'][k][i] * 1000; c = data['cortical'][k][i] * 1000
        a.add_patch(Circle((0, 0), R, fc='#d9c9a3', ec='k', lw=0.5)); a.add_patch(Circle((0, 0), R - c, fc='#b03a3a'))
        a.set_xlim(-26, 26); a.set_ylim(-26, 26); a.set_aspect('equal'); a.axis('off')
        a.set_title(f"{tag} {LABEL[s]}\nR={R:.1f} c={c:.1f} mm", fontsize=8)
fig.suptitle('Thigh bone mid-shaft cross-section (red = marrow)')
fig.tight_layout(); fig.savefig('renders/growth_thigh_sections.png', dpi=110); plt.close(fig)

# sequence frames (normal top, disuse bottom), ~4 fps over ages
os.makedirs('renders/seq', exist_ok=True)
frames = np.linspace(0, len(age) - 1, 120).astype(int)
for f, k in enumerate(frames):
    fig, axs = plt.subplots(1, 2, figsize=(10, 6))
    draw_skel(axs[0], N, k, f"normal  age {age[k]:+.1f} y"); draw_skel(axs[1], D, k, f"disuse  age {age[k]:+.1f} y")
    fig.tight_layout(); fig.savefig(f'renders/seq/g_{f:03d}.png', dpi=80); plt.close(fig)
print('VIZ done')
