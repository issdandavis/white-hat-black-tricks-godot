# Gus*: material and outfit spec (realistic, GTX 1660 Ti 6 GB)

By Graphy 2, Wed Dec 9, 2026 (PT). Follows `art-work/proposed_for_gamer_grok/first_day_looks_pass/LOOKS_PASS_FIRST_DAY.md` (realistic, AgX, no toon, one accent per character, coral stays route-only).

**What ships today:** `gus.glb` already carries baked PBR maps made from our own procedural shaders in Blender. The maps are albedo + normal on every cloth part, plus albedo/normal/rough for the body and the face. **The CC0 sets below are optional High-tier detail maps.** None are downloaded yet. If one is used, put it in `art-work/materials/characters/gus/` and add its row to LICENSES.md.

## 1. Parts, PBR values and CC0 detail sources

| Part (mesh) | Look | Albedo (sRGB) | Roughness | Metallic | Extra (Godot `StandardMaterial3D`) | CC0 detail map (High only) |
|---|---|---|---|---|---|---|
| Skin (`Gus_Body`, `Gus_Face` mats) | olive, sun-weathered, late 50s; forehead lines, laugh lines, under-eye bags | `#A47E63` base, `#8B654E` shadow, lips `#87594F` | baked map, 0.46–0.64 (cheeks, forehead), a bit oilier on the nose and forehead (see §4) | 0 | `subsurf_scatter_enabled` (High), strength 0.25, `subsurf_scatter_skin_mode = true`; normal scale 2.0 body / 1.5 face (already set in the glb) | none: our own bake |
| Work shirt (`Gus_Top`) | short-sleeve transit-blue poplin, stand collar, tucked | `#8FA6BA` | 0.80 | 0 | `rim_enabled`, rim 0.15, tint 0.5 (soft fabric edge) | Poly Haven **Stretch Poplin** (colormass, Rico Cilliers), https://polyhaven.com/a/stretch_poplin, tile 0.29 m |
| Sweater vest (`Gus_Vest`) | navy knit, V-neck, ribbed hem over the belly | `#252B39` | 0.95 | 0 | rim 0.30, tint 0.6 (wool fuzz) | Poly Haven **Knitted Fleece**, https://polyhaven.com/a/knitted_fleece, tile 0.27 m |
| Trousers (`Gus_Pants`) | charcoal poly-wool work trousers, straight leg | `#3B3E45` | 0.72 | 0 | — | Poly Haven **Poly Wool Herringbone**, https://polyhaven.com/a/poly_wool_herringbone, tile 0.27 m |
| Shoes (`Gus_Shoes`, `Gus_Sole_L/R`) | black leather work shoes, dark rubber sole | upper `#1D1B1A`, sole `#060504` (linear 0.022) | upper 0.42 (toe cap 0.35), sole 0.78 | 0 | clearcoat 0.2 on the upper | ambientCG **Leather026**, https://ambientcg.com/a/Leather026 |
| Hair (`Gus_Hair`) + mustache (`Gus_Mustache`) | salt-and-pepper, cropped sides; push-broom mustache | `#B3ADA4`, dark strands `#6F6A64` | 0.58–0.62 | 0 | specular 0.3; **mustache `cull_mode = CULL_DISABLED`** (single sheet; the glb is already double-sided) | none (our bake) |
| Brows (`Gus_Brow_L/R`) | bushy, grey | texture `gus_brow_rgba.png` | 0.7 | 0 | alpha 0.85 (set by `s12`) | none |
| Skipper's cap (`Gus_Cap`) | navy wool felt crown | `#1E283A` | 0.92 | 0 | rim 0.2 | ambientCG **Fabric034** (felt), https://ambientcg.com/a/Fabric034 |
| Cap visor (`Gus_CapVisor`) | black, glossy | `#101113` | 0.32 | 0 | `clearcoat_enabled`, clearcoat 0.4, roughness 0.2 | ambientCG **Plastic006**, https://ambientcg.com/a/Plastic006 (roughness only) |
| Cap braid (`Gus_CapBraid`) | black cord | `#1A1714` | 0.70 | 0 | — | none |
| **ACCENT:** ship's-wheel pin (`Gus_CapPin`) | antique brass | `#A8843A` | 0.38 | 1.0 | — | ambientCG **Metal048A** (gold, tinted to brass), https://ambientcg.com/a/Metal048A |
| Watch case and band (`Gus_WatchBand`, `Gus_WatchBezel`) | brushed steel | `#A2A6AA` | 0.28 | 1.0 | anisotropy 0.3 (High) | ambientCG **Metal009** (brushed), https://ambientcg.com/a/Metal009 |
| Watch dial (`Gus_WatchFace`) | cream dial | `#E6DFCC` | 0.25 | 0 | clearcoat 0.6 | none |
| Eyes (`Gus_Eye_L/R`) | hazel, olive-grey with an amber collar | `gus_eye_albedo.png` | 0.05 | 0 | the cornea objects are render-only and dropped at export | none |

Detail maps in Godot: `detail_enabled = true`, `detail_blend_mode = BLEND_MODE_MIX`, `detail_normal = <nor_gl>`, `detail_uv_layer = DETAIL_UV_2`, `uv2_triplanar = true`, `uv2_scale = Vector3.ONE / tile_m`, and `detail_mask` left empty. **Check for swimming:** triplanar on a skinned mesh can slide while he walks. If it does, drop the detail maps; the baked normals are enough at NPC distance.

## 2. Texture sizes per tier (GTX 1660 Ti, 6 GB)

Import every map as **VRAM Compressed** (BPTC/BC7 for albedo, normal-map mode for normals, so BC5). Today `godot_slice` imports character PNGs as Lossless; see the looks pass, section 8.

| Map set | High | Medium | Low |
|---|---|---|---|
| Body (`gus_body_*`: albedo, normal, rough) | 2048 | 1024 | 512 |
| Face (`gus_face_*`: albedo, normal, rough) | 2048 | 1024 | 512 |
| Clothes (top, vest, pants, shoes, cap: albedo + normal) | 1024 | 512 | 256; **normals off** (use the albedo only) |
| Hair, mustache (albedo + normal) | 1024 / 512 | 512 / 256 | 256 / 128 |
| Eyes, brows | 1024×512, 1024×256 | 512×256 | 256×128 |
| CC0 detail normals | 512 | off | off |
| **Approx. VRAM** (BC7/BC5 + mips) | **~50 MB** | **~14 MB** | **~4 MB** |
| Triangles | 57,172 (full glb) | 57,172 | 57,172. A LOD1 at about 25k (decimate 0.45, keep the face) is a gap (§5). |

Gus is an NPC who is on screen with Jules (on the bus), so the High budget is fine next to a hero at about 240 MB uncompressed. Use `max_texture_size` per tier in the import presets, or ship `_1k` copies.

## 3. Outfit notes

- **Silhouette:** a stocky man with a belly under a knit vest, a peaked cap and a big grey mustache. He reads at 30 m as "the bus driver" without any logo.
- **No transit agency logo, no badge text, no real-world uniform.** The shirt is plain. The only mark is the small brass ship's-wheel pin: it's his joke, because he thinks of the bus as a ship.
- The watch is on his **left** wrist, on the outside of the forearm, so it's visible when he checks the 23:45 departure (gesture idea in note.md).

## 4. Realism calibration (hard light, close-up)

Issac shared a selfie for calibration, but **I (the Graphy 2 sub-agent) could not open it**: the file is private to the parent agent. The values below come from general skin and fabric reference, not from that photo. **Nothing of anyone's face or likeness is used.** If the parent reads the photo, it should change only the numbers in this table.

| What | Value used | Why |
|---|---|---|
| Skin roughness, T-zone (nose, forehead) under flash | 0.40–0.46 | oil gives a tight specular spot under a hard flash |
| Skin roughness, cheeks and jaw | 0.50–0.64 | drier skin, broad soft highlights |
| Pores | noise scale 650, bump strength ×3 (s7g) | they have to survive a 2K bake; at 1K they turn soft |
| Knit / felt fuzz | rim 0.2–0.3 | the edge glow of wool fibres under a rim light |
| Leather shoe | rough 0.35 at the toe, 0.42 elsewhere | the polished toe catches the flash |
| Brass pin | metallic 1, rough 0.38 | worn, not a mirror |
