"""Contact sheets from jules-godot-check/dive_shots (Godot Forward+) -> dive/lampwell/previews/, plus the wear-mask preview."""
import os
from PIL import Image, ImageDraw, ImageFont
SH = "/workspace/jules-godot-check/dive_shots"; ART = "/workspace/college-hacker-game/art-work"; OUT = f"{ART}/dive/lampwell/previews"; os.makedirs(OUT, exist_ok=True)
F = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
font = ImageFont.truetype(F, 22); big = ImageFont.truetype(F, 32)
def sheet(items, cols, cw, ch, title, path):
    rows = (len(items) + cols - 1) // cols; s = Image.new("RGB", (cols * cw, rows * (ch + 34) + 60), "#14191A"); d = ImageDraw.Draw(s)
    d.text((14, 12), title, fill="#E8D6A0", font=big)
    for i, (lab, im) in enumerate(items):
        x, y = (i % cols) * cw, 60 + (i // cols) * (ch + 34); s.paste(im.convert("RGB").resize((cw, ch)), (x, y)); d.text((x + 8, y + ch + 4), lab, fill="#E6DFD0", font=font)
    s.save(path); print(path, s.size)
ld = lambda n: Image.open(f"{SH}/lw_{n}.png")
court = ["court_hero_from_arch", "court_high_wide", "court_lampwell_close", "court_colonnade_walk", "court_edge_into_fog", "court_thirdperson_3_8m"]
sheet([(n, ld(n)) for n in court], 2, 768, 432, "Lampwell Threshold court, Godot 4 Forward+ (80 m court, Jules 1.8 m for scale)", f"{OUT}/court_contact_sheet.png")
kit = ["lw_paving_4x4", "lw_wall_4m", "lw_column_8_5m", "lw_beam_8m", "lw_lamp_bowl", "lw_threshold_arch", "lw_lampwell_16m", "lw_court_edge_4m", "lw_channel_4m", "lw_banner"]
sheet([(n, ld(n)) for n in kit], 3, 640, 360, "Lampwell kit pieces (LOD0), Godot 4 Forward+", f"{OUT}/kit_contact_sheet.png")
lod = ["lw_column_8_5m", "lw_threshold_arch", "lw_lampwell_16m", "lw_lamp_bowl"]
sheet([(n + " LOD0 left / LOD1 right", ld(n + "_lod0_vs_lod1")) for n in lod], 2, 768, 432, "LOD0 vs LOD1", f"{OUT}/lod_contact_sheet.png")
# wear masks
T = f"{ART}/characters/3d/textures"; W = f"{T}/wear"; items = []
for g in ("hoodie", "jeans", "shoes", "cap"):
    a = Image.open(f"{T}/jules_{g}_albedo.png").convert("RGB"); m = Image.open(f"{W}/jules_{g}_wear_mask.png"); r, gg, b, al = m.split()
    items.append((f"{g} albedo", a)); items.append((f"{g} mask RGB", Image.merge("RGB", (r, gg, b)))); items.append((f"{g} mask A", al.convert("RGB")))
sheet(items, 6, 380, 380, "Jules wear masks (R/G/B/A channels, see WEAR_SHADER_NOTE.md)", f"{W}/wear_masks_preview.png")
