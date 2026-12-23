from pathlib import Path
p=Path('/workspace/shared-tools/skatepark_ml/tests/test_mocap_blender.py'); s=p.read_text()
s=s.replace('''    p0 = np.zeros(20); p1 = np.zeros(20)
    v0 = np.full(20, 0.3); v1 = np.zeros(20)''','''    from motion_packs.body_dofs import DOF_LOWER, DOF_UPPER\n    mid = 0.5 * (DOF_LOWER + DOF_UPPER)  # interior pose, away from the limits\n    p0 = mid.copy(); p1 = mid.copy()
    v0 = np.full(20, 0.3); v1 = np.zeros(20)''')
s=s.replace('''    assert np.allclose(cos, 0.0)  # cosine with equal endpoints stays put''','''    assert np.allclose(cos, mid)  # cosine with equal endpoints stays put''')
p.write_text(s)
