"""Pack the CC0 Poly Haven terrain layers into two Texture2DArray strips for terrain_splat.gdshader.
textures/packed/terrain_albedo_rough_array.png : 1024 x (1024*6), RGB = albedo (sRGB), A = roughness
textures/packed/terrain_normal_array.png       : 1024 x (1024*6), RGB = OpenGL normal (+Y up)
Layer order is the shader's: 0 asphalt, 1 town gravel, 2 trail dirt, 3 forest duff, 4 mossy rock, 5 wetland mud.
Ours (project) packing of CC0 sources."""
import os, json
from PIL import Image
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(KIT, "textures", "src"); OUT = os.path.join(KIT, "textures", "packed"); os.makedirs(OUT, exist_ok=True)
LAYERS = ["worn_asphalt", "gravel_floor_02", "stony_dirt_path", "forest_floor", "mossy_rock", "brown_mud_leaves_01"]
S = 1024
ar = Image.new("RGBA", (S, S * len(LAYERS))); nm = Image.new("RGB", (S, S * len(LAYERS)))
for i, L in enumerate(LAYERS):
    d = Image.open(os.path.join(SRC, L, f"{L}_diff_1k.jpg")).convert("RGB").resize((S, S), Image.LANCZOS)
    r = Image.open(os.path.join(SRC, L, f"{L}_rough_1k.jpg")).convert("L").resize((S, S), Image.LANCZOS)
    n = Image.open(os.path.join(SRC, L, f"{L}_nor_gl_1k.jpg")).convert("RGB").resize((S, S), Image.LANCZOS)
    dr = d.copy(); dr.putalpha(r); ar.paste(dr, (0, i * S)); nm.paste(n, (0, i * S))
ar.save(os.path.join(OUT, "terrain_albedo_rough_array.png")); nm.save(os.path.join(OUT, "terrain_normal_array.png"))
json.dump({"layers": LAYERS, "slices": len(LAYERS), "size": S}, open(os.path.join(OUT, "terrain_layers.json"), "w"), indent=1)
print("packed", LAYERS)
