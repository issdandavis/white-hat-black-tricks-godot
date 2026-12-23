# Live Grok vision pass on real Godot frames (arcade_lab parry_pulse)

    ./arcade-test rubric examples/vertical-slice/arcade-lab-godot --vision grok \
        --out examples/vertical-slice/arcade-lab-godot/live-grok-vision/rubric.json

Run Wed Dec 9, 2026 (PT), `grok-4-1-fast-non-reasoning`: 7 calls (budget 10), 0 errors, ~0.74 s mean latency.
Frames came from a rendered arcade_lab bridge (xvfb + opengl3) on a snapshot copy of arcade_lab.

- V1 pass: the model put the tell onset at frame 3, 2 and 2 (truth 3; +/-2 allowed).
- V2 pass: read `000366` exactly at 1x and at 0.5x phone size.
- V3 pass (metric only): arcade_lab has no juice-off view yet, so there is no A/B pair to ask about.
- V4 pass: script only, worst 3.96:1 under protan/deutan simulation.
- V5 FAIL (model vs metric disagree): the model counted 4 distractors on `frames/tell_e00_4.png`; the pixel metric found 1.
  The likely cause is the 3 faint concentric background rings, which can read as extra "rings" next to the real ring tell.
  It is advisory (the gate still passes at 4/5 with V4), but it is worth a look: dim or remove the static background rings
  while a ring tell is on screen.
