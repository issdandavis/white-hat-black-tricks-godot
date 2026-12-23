"""Compose the Dec 10 academy proof images (scratch, not shipped)."""
from PIL import Image, ImageDraw, ImageFont
import os, sys, json
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
out = sys.argv[1]
st = {i: json.load(open(f"/workspace/college-hacker-game/art-work/world_kit/props/{i}.stats.json")) for i in ["tv_news_monitor", "arcade_cabinet_spy", "backroom_booth_lamp", "origin_locker_trunk"]}
# 1 lineup
im = Image.open("/tmp/acad_lineup_fin2.png").convert("RGB").crop((0, 230, 1600, 760))
S = Image.new("RGB", (1600, 530 + 56 + 92), (14, 15, 18)); d = ImageDraw.Draw(S)
d.text((14, 12), "Graphy 2 World Graphics Kit - academy / backroom / origin props (Dec 10)  -  Godot 4.7.2 Forward+, golden hour", font=ImageFont.truetype(F, 20), fill=(255, 204, 64))
S.paste(im, (0, 56))
labels = [(160, "tv_news_monitor", "news ticker shader"), (440, "arcade_cabinet_spy", "Dead Drop CRT + marquee"),
          (828, "backroom_booth_lamp", "booth + banker's pendant (2.7 m ceiling)"), (1344, "origin_locker_trunk", "variants 0 Flats | 1 Scholar | 2 Runner")]
y0 = 56 + 530 + 8
for x, pid, sub in labels:
    t = f"{pid}"; s2 = f"{st[pid]['tris']} tris  -  {sub}"
    w1 = d.textlength(t, font=ImageFont.truetype(F, 17)); w2 = d.textlength(s2, font=ImageFont.truetype(FR, 13))
    xx = max(8, min(1600 - max(w1, w2) - 8, x - max(w1, w2) / 2))
    d.text((xx, y0), t, font=ImageFont.truetype(F, 17), fill=(240, 236, 226)); d.text((xx, y0 + 24), s2, font=ImageFont.truetype(FR, 13), fill=(190, 190, 186))
d.text((14, y0 + 52), "All original (ours): Blender 5.3 procedural meshes, PIL textures. Origin bottom-centre, front +Z, scale 1.0, convex colliders. Registered in prop_catalog.json.", font=ImageFont.truetype(FR, 13), fill=(160, 160, 156))
for o in out.split(","): S.save(os.path.join(o, "godot_academy_news_arcade_props.png"))
print("lineup", S.size)
# 2 backroom cutscene sheet
main = Image.open("/tmp/acad_fin_table_two_shot.png").convert("RGB")
tiles = [("/tmp/acad_fin_over_shoulder_a.png", "over_shoulder_a", "A's shoulder, open side; blind stripes"), ("/tmp/acad_fin_over_shoulder_b.png", "over_shoulder_b", "mirror; cool fill on Jules"),
         ("/tmp/acad_fin_doorway_reveal.png", "doorway_reveal", "from Marquee Alley, 4 s push-in"), ("/tmp/acad_cafetv.png", "Cafe corner TV", "news screen facing Marquee Alley")]
tw, th = 392, 220
S = Image.new("RGB", (1600, 48 + 900 + 50 + th + 52), (14, 15, 18)); d = ImageDraw.Draw(S)
d.text((14, 12), "Godfather-style backroom two-shot (table_two_shot) - Godot 4.7.2 Forward+, sodium night, in harbor_valley_world.tscn", font=ImageFont.truetype(F, 20), fill=(255, 204, 64))
S.paste(main, (0, 48))
d.text((14, 48 + 900 + 8), "Warm amber top light from the banker's pendant (#FFB25E, shadowed) | cool blind-striped window fill (#8FB0FF) | HARBOR NEWS 7 TV + Dead Drop glow. Actors: Jules + Mara sit poses.", font=ImageFont.truetype(FR, 14), fill=(220, 218, 210))
d.text((14, 48 + 900 + 28), "WKGodfatherCutsceneRig.play_shot(preset, SpeakerA, SpeakerB) - the other 3 presets + the cafe TV:", font=ImageFont.truetype(FR, 14), fill=(190, 190, 186))
for i, (p, cap, sub) in enumerate(tiles):
    t = Image.open(p).convert("RGB").resize((tw, th)); x = 8 + i * (tw + 8); y = 48 + 900 + 50
    S.paste(t, (x, y)); d.text((x + 2, y + th + 4), cap, font=ImageFont.truetype(F, 15), fill=(240, 236, 226)); d.text((x + 2, y + th + 26), sub, font=ImageFont.truetype(FR, 12), fill=(180, 180, 176))
for o in out.split(","): S.save(os.path.join(o, "godot_godfather_backroom_cutscene.png"))
print("cutscene", S.size)
