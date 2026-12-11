# Jules wear masks (default kit): material / shader note

Four RGBA masks, 1024², **linear data** (import with `Compress > Mode: Lossless`/VRAM Compressed *Detect 3D off*, sRGB **off**). They are rasterised into each garment's existing UVMap from rest-pose positions (`src/char3d/s22_wear_dump.py` → `s23_wear_masks.py`), so they line up with `jules_<garment>_albedo.png`. Jules's glb is **not** changed by them: they are overlay textures for a game-side material (`next_pass` or an extra Albedo/Roughness mix in a `ShaderMaterial` copy of the glb's material).

| File | R | G | B | A |
|---|---|---|---|---|
| `jules_shoes_wear_mask.png` | **right** toe scuff | **left** toe scuff | unused (0) | dust/grit, heavier near the sole |
| `jules_jeans_wear_mask.png` | hem dirt line | hem fray / uneven | knee scuff (light) | 1 (full coverage) |
| `jules_hoodie_wear_mask.png` | sleeve coordinate, 0 elbow to 1 cuff | cuff band | unused (0) | lint / pilling |
| `jules_cap_wear_mask.png` | sweatband line | crown sun-fade | unused (0) | 1 |

Left and right shoes have separate UV halves, so R and G scuff independently (notes: right toe first at Rebel +1, both at +2).

## Params (from CORE_LOOP_VISUAL_NOTES §1.2)
`wear_kind` 0..1 = `max(kind_cold, 0)/3`, `wear_cold` 0..1 = `max(-kind_cold, 0)/3`, `wear_rebel` 0..1 = `max(rule_rebel, 0)/3`, `wear_rule` 0..1 = `max(-rule_rebel, 0)/3`. Step = the integer (0..3); the 4 looks are a quantised ramp so they read as steps, not a fade: `step_w = floor(w*3+0.5)/3`.

## Shader sketch (Godot 4 spatial, fragment)
```glsl
uniform sampler2D wear_mask : hint_default_black, filter_linear_mipmap;  // the garment's mask
uniform float wear_rebel = 0.0;  // 0, 1/3, 2/3, 1
uniform float wear_rule = 0.0;
uniform float wear_cold = 0.0;
// shoes
float st = floor(wear_rebel * 3.0 + 0.5);
vec4 m = texture(wear_mask, UV);
float scuff = max(m.r * step(0.5, st), m.g * step(1.5, st));          // right toe at 1, both at 2
ALBEDO = mix(ALBEDO, ALBEDO * vec3(1.35, 1.3, 1.25), scuff * 0.7);     // pale scuff on dark shoe
ROUGHNESS = mix(ROUGHNESS, 0.95, scuff);
ALBEDO = mix(ALBEDO, vec3(0.30, 0.26, 0.20), m.a * step(2.5, st) * 0.35);  // step 3 dust
// Rule: wiped shoes = global tint
ALBEDO *= 1.0 + 0.18 * floor(wear_rule * 3.0 + 0.5) / 3.0;
```
Jeans: `hem dirt = m.r * step(2.5, st) * 0.5` toward `#4A4034`; `fray = m.g * step(1.5, st)` darkens/lightens the hem and adds +0.08 roughness. Hoodie sleeves: the sleeve coordinate `m.r` lets the shader fake a **push-up** (Kind step 2-3) by lightening and wrinkling the normal where `m.r > 1 - push` with `push = 0.25 * kind_step`; real sleeve length is a mesh toggle (below). Cap: `m.r * step(2.5, rebel_step)` sweat line, `m.g * step(1.5, rebel_step)` fade.

## What the textures cannot do (toggles needed in the game, not built)
- **Zip height** (hoodie): front and back share UV texels in the hoodie unwrap, so a front-only zip mask is not possible; use a bone/blendshape or a swap of the zip-pull mesh.
- **Sleeve length / cuff roll** (`cuff_roll_l`), **bead on strap** (`bead_strap_l`), **loose lace** (`lace_loose_r`), **backpack half-open** (`pack_half_open`), **cap brim pitch**: mesh or bone toggles, not textures. Nothing here changes `jules.glb` for them. The coral pull stays one object.
- Shoe "wiped" (Rule) is a global tint, as above (the shoe UVs are a top-down projection; a height band is not maskable).
