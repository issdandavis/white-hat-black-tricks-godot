# embodied_trainer (MIT)

Trains EmbodiedBody policies (tools/embodied_body_godot) with a numpy evolution strategy against one headless Godot running N bodies in lock-step.

    python3 train.py --stage crawl --gens 300 --bodies 49 --out runs/crawl            # fresh
    python3 train.py --stage crawl --out runs/crawl --resume --gens 600               # continue
    python3 train.py --stage walk --init-from runs/stand/policy_best.json --out runs/walk
    python3 evaluate.py runs/crawl/policy_best.json --stage crawl --seconds 10 --bodies 16 --compare-python
    nohup ./run_curriculum.sh > runs/curriculum.log 2>&1 &                           # whole curriculum, unattended

- Stages are in `curriculum.py`: roll (supine → prone), crawl (quadruped forward), stand (stay up), getup, walk. Each stage has its own reward shaping.
- Each run writes `log.csv`, `curve.png`, `checkpoint.json` (every --checkpoint-every gens, which lets you resume), `policy_latest.json` and `policy_best.json`.
- `protocol.py` uses "embodied-train/1": a 4-byte LE length followed by JSON, with float arrays sent as base64 float32. It waits for other Godot processes, so only one Godot runs on the box at a time.
- `policy.py` is the CPG + MLP policy (it matches GDScript EmbodiedPolicy; see tests/fixtures/policy_parity.json). `es.py` is OpenAI-ES with antithetic sampling, centered ranks and Adam.
- Tests: `python3 -m pytest tests`. A fake Godot server covers the protocol and train loop.

## Credits (ideas only; all code here is original)
- Salimans, Ho, Chen, Sidor, Sutskever, "Evolution Strategies as a Scalable Alternative to Reinforcement Learning" (2017): antithetic sampling, centered-rank fitness shaping, observation normalization.
- Kingma & Ba, "Adam" (2015): optimizer used on the ES gradient estimate.
- Ijspeert, "Central pattern generators for locomotion control in animals and robots" (2008): sine-oscillator CPG prior that the MLP corrects.
- Tassa, Erez, Todorov, "Synthesis and stabilization of complex behaviors through online trajectory optimization" (2012) and the MuJoCo humanoid convention: implicit-PD idea and armature (rotor inertia) for stable stiff joints at a coarse time step.
- Heess et al., "Emergence of Locomotion Behaviours in Rich Environments" (2017) and Yu, Turk, Liu, "Learning Symmetric and Low-energy Locomotion" (2018): curriculum and reward-shaping ideas (progress, upright, energy penalty).
