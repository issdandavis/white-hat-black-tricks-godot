# HUSKY research (Dec 17, 2026)
Paper: https://arxiv.org/abs/2602.03205 (v2, RSS 2026) | Page: https://husky-humanoid.github.io/ | Code: https://github.com/TeleHuman/humanoid_skateboarding (CC BY-NC 4.0)
Repo: mjlab training (src/mjlab_husky), rsl_rl+AMP, dataset (human_push_1/2.npy, ref poses), ckpts/test.pt+.onnx, xmls/skateboard.xml + g1.xml, test_scene.
skateboard.xml: board_tilt_joint range +-0.2 rad, truck joints +-0.1, equality polycoef -0.577; code tilt stiffness 15.0 damping 0.5, truck 10.0/0.5.
Paper App. H: identified Kp/Kd 34.835/0.540 (T=0.107s) and 14.677/0.402 (T=0.185s).
Full details are in the COS-11 report.
