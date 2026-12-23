# Live Grok vision pass on the vertical-slice frames

Command (key read from `XAI_API_KEY`; never printed or stored):

    ./arcade-test rubric examples/vertical-slice --vision grok --out examples/vertical-slice/live-grok-vision/rubric.json

Run Wed Dec 9, 2026 (PT) with `grok-4-1-fast-non-reasoning`: 10/10 budgeted calls, 0 errors, ~0.8 s mean latency.
Result: 5/5 items pass and model + pixel metric agree on every item.

- V1: the model picked frame 3 (the true tell onset) on 3 of 3 strips.
- V2: exact HUD transcription (`000470`, `09.1`, `2/3`) at 1x and at the 0.5x phone-size frame (3 of 3, 100 %).
- V3: preferred the juiced variant from both screen positions (3 of 3, no position bias).
- V4: script only (worst 3.77:1 under protan/deutan simulation).
- V5: the model counted 2 distractors (cap 3), which matches the pixel metric.
