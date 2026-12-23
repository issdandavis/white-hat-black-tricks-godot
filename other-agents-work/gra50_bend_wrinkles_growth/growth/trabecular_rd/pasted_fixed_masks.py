import numpy as np
from scipy.ndimage import convolve

# 1. 3D Voxel Grid Setup (Z = longitudinal load axis, Y/X = cross-section)
NZ, NY, NX = 80, 64, 64
STEPS = 600
dt = 1.0

# Reaction-diffusion parameters tuned for interconnected 3D trabecular struts
Du, Dv = 0.16, 0.08
F, k = 0.035, 0.060  # Feed and kill rates (sponge/labyrinth regime)

# Anisotropic 3D Laplacian kernel (stronger vertical connectivity along Z)
kernel = np.zeros((3, 3, 3), dtype=np.float32)
kernel[1, 1, 1] = -6.8
kernel[0, 1, 1] = kernel[2, 1, 1] = 1.4  # Z-axis (axial load alignment)
kernel[1, 0, 1] = kernel[1, 2, 1] = 1.0  # Y-axis
kernel[1, 1, 0] = kernel[1, 1, 2] = 1.0  # X-axis

# 2. Define Bone Geometry Mask (Cortical Shell + Marrow Cavity)
z, y, x = np.ogrid[:NZ, :NY, :NX]
cy, cx = NY / 2.0, NX / 2.0
radius = np.sqrt((y - cy)**2 + (x - cx)**2)

outer_radius = 28.0
inner_radius = 22.0
# FIX (minimal): ogrid masks are (1,64,64); broadcast to the full (80,64,64) grid
bone_mask = np.broadcast_to(radius <= outer_radius, (NZ, NY, NX)).copy()
cortical_shell = np.broadcast_to(radius > inner_radius, (NZ, NY, NX)) & bone_mask

# 3. Initialize Chemical / Morphogen Fields (U = substrate, V = mineralized bone)
rng = np.random.default_rng(42)
U = np.ones((NZ, NY, NX), dtype=np.float32)
V = np.zeros((NZ, NY, NX), dtype=np.float32)

# Seed random osteogenic nucleation sites inside the marrow cavity
seed_mask = (radius <= inner_radius) & (rng.random((NZ, NY, NX)) < 0.08)
V[seed_mask] = 0.5
U[seed_mask] = 0.5

# 4. Growth Loop
for step in range(STEPS):
    Lu = convolve(U, kernel, mode='nearest')
    Lv = convolve(V, kernel, mode='nearest')
    
    uvv = U * V * V
    U += dt * (Du * Lu - uvv + F * (1.0 - U))
    V += dt * (Dv * Lv + uvv - (F + k) * V)
    
    # Enforce dense outer cortical wall and zero outside bone
    V[cortical_shell] = 0.85
    V[~bone_mask] = 0.0
    U[~bone_mask] = 1.0

# 5. Threshold Voxel Array into Binary Bone Structure (1 = Bone, 0 = Pore)
bone_voxels = (V > 0.25).astype(np.uint8)
porosity = 1.0 - np.mean(bone_voxels[bone_mask])

print(f"Voxel Grid Shape: {bone_voxels.shape}")
print(f"Overall Bone Porosity: {porosity:.2%}")


# ---- part 2 as pasted ----
from skimage.measure import marching_cubes

verts, faces, normals, _ = marching_cubes(V, level=0.25)

with open("trabecular_bone_fixed_asis.stl", "w") as f:
    f.write("solid bone\n")
    for face in faces:
        n = normals[face[0]]
        f.write(f"  facet normal {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}\n    outer loop\n")
        for idx in face:
            v = verts[idx]
            f.write(f"      vertex {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
        f.write("    endloop\n  endfacet\n")
    f.write("endsolid bone\n")

import time
np.savez_compressed("run_asis.npz", U=U, V=V, bone_voxels=bone_voxels, bone_mask=bone_mask, cortical_shell=cortical_shell)
print("verts", len(verts), "faces", len(faces))
