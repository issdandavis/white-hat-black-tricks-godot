"""Route-colour materials (punch list #20): coral #FF3D6B / gold #FFCC40 for everything you can ride, climb or use.
Writes Godot StandardMaterial3D .tres files + paint-strip PNGs to proposed_for_gamer_grok/materials/route/. Own art (numpy + Pillow).
Paths inside the .tres assume the folder lands at res://assets/materials/route/ (change the prefix if you put it elsewhere)."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
OUT = "/workspace/college-hacker-game/art-work/proposed_for_gamer_grok/materials/route/"
os.makedirs(OUT, exist_ok=True)
PFX = "res://assets/materials/route/"
rng = np.random.default_rng(20)
CORAL, GOLD, SOFTPINK = "FF3D6B", "FFCC40", "D96FA6"
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))

def paint_strip(name, hexcol, w=1024, h=128, nosing=False):
    """Painted strip, tileable along its length (u). Alpha edge is slightly ragged; scuffs and a few chips; optional dark nosing lines."""
    base = np.array(rgb(hexcol))
    y = np.linspace(0, 1, h)[:, None]; x = np.arange(w)[None, :]
    n1 = rng.random((h // 8, w // 16)); n1 = np.asarray(Image.fromarray((n1 * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)).astype(float) / 255
    n2 = rng.random((h, w))
    scuff = 0.9 + 0.12 * (n1 - 0.5) + 0.05 * (n2 - 0.5)
    chips = (n2 > 0.9985).astype(float)
    col = base[None, None, :] * scuff[..., None]
    col = col * (1 - 0.35 * chips[..., None]) + 0.0
    if nosing:   # a thin darker line along the lip and a second worn line, like a painted stair nosing
        for yy, k in ((int(h * 0.08), 0.55), (int(h * 0.92), 0.7)):
            col[yy - 2:yy + 2, :, :] *= k
    edge = np.minimum(y, 1 - y) * h   # pixel distance to the long edges
    ragged = 2.5 + 2.0 * (np.asarray(Image.fromarray((rng.random((1, w // 8)) * 255).astype(np.uint8)).resize((w, 1), Image.BICUBIC)).astype(float) / 255)
    a = np.clip((edge - ragged * 0.5) / 2.0, 0, 1)
    a = np.broadcast_to(a, (h, w)) * (1 - 0.0 * n2)
    out = np.dstack([col.clip(0, 1) * 255, np.broadcast_to(a, (h, w)) * 255]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT + name)

def tres(name, color, rough=0.5, metallic=0.0, emission=None, emission_energy=0.0, tex=None, alpha=False, uv_scale=(1, 1), spec=0.5, comment=""):
    r, g, b = rgb(color)
    L = ['[gd_resource type="StandardMaterial3D" load_steps=%d format=3]' % (2 if tex else 1)]
    if tex: L.append('[ext_resource type="Texture2D" path="%s%s" id="1"]' % (PFX, tex))
    L += ["", "[resource]", 'resource_name = "%s"' % name]
    if comment: L.append("; " + comment)
    if alpha: L += ["transparency = 1", "cull_mode = 2"]
    L.append("albedo_color = Color(%.4f, %.4f, %.4f, 1)" % (r, g, b))
    if tex: L.append('albedo_texture = ExtResource("1")')
    L += ["metallic = %.2f" % metallic, "metallic_specular = %.2f" % spec, "roughness = %.2f" % rough]
    if emission:
        er, eg, eb = rgb(emission)
        L += ["emission_enabled = true", "emission = Color(%.4f, %.4f, %.4f, 1)" % (er, eg, eb), "emission_energy_multiplier = %.2f" % emission_energy]
    if uv_scale != (1, 1): L.append("uv1_scale = Vector3(%.1f, %.1f, 1)" % (uv_scale[0], uv_scale[1]))
    open(OUT + name + ".tres", "w").write("\n".join(L) + "\n")

paint_strip("route_strip_coral.png", CORAL); paint_strip("route_strip_gold.png", GOLD); paint_strip("stair_nosing_gold.png", GOLD, nosing=True)
tres("route_rail_coral", CORAL, 0.38, 0.0, CORAL, 0.35, comment="all handrails, grind rails, climb rails")
tres("route_ledge_gold", GOLD, 0.5, 0.0, GOLD, 0.06, comment="ledge ends, rideable edges, hero trim")
tres("route_door_gold", GOLD, 0.45, 0.0, GOLD, 0.05, comment="usable door leaf")
tres("route_door_frame_coral", CORAL, 0.45, 0.0, None, 0.0, comment="usable door frame")
tres("route_stair_nosing_gold", GOLD, 0.55, 0.0, None, 0.0, tex="stair_nosing_gold.png", alpha=True, uv_scale=(6, 1), comment="strip on the front edge of each tread (a thin quad)")
tres("route_strip_coral", CORAL, 0.55, 0.0, None, 0.0, tex="route_strip_coral.png", alpha=True, uv_scale=(4, 1), comment="painted line on a ledge top or rail base")
tres("route_strip_gold", GOLD, 0.55, 0.0, None, 0.0, tex="route_strip_gold.png", alpha=True, uv_scale=(4, 1), comment="painted line on a ledge top or rail base")
tres("laundromat_stair_slab_calm", "D9D6CF", 0.92, 0.0, None, 0.0, comment="replaces the hot-pink/gold slab: calm concrete, the gold nosing strip does the talking")
tres("sign_neon_soft", SOFTPINK, 0.5, 0.0, SOFTPINK, 0.6, comment="SPINS sign and other pink shop neon: chroma 0.146 vs coral 0.228 and old neon pink 0.252")
print("route materials written")
