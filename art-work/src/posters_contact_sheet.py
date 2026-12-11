"""Rebuild posters/CONTACT_SHEET.png (review only, not for the game)."""
import os
from PIL import Image, ImageDraw
from posterlib import font
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../posters")
rows = [["mural_zeus_chief_lightning_officer_2048x1024.png", "ad_hermes_express_2048x512.png"],
        ["ad_harbor_transit_2048x512.png", "board_cafe_quest_board_1024x1024.png", "board_cafe_chalkboard_1024x1024.png"],
        ["poster_atlas_fitness_1024x1408.png", "poster_joust_night_1024x1408.png", "sign_rocket_ride_1024x1024.png"],
        ["quiet_name_log_page_1024x1408.png", "quiet_printed_write_up_1024x1408.png", "quiet_carved_bird_on_shelf_1024x1024.png"],
        ["poster_zeus_chief_lightning_officer_1024x1408.png"]]
W, pad, rh = 2800, 30, [600, 600, 760, 760, 760]
H = 110 + sum(r + 60 for r in rh) + pad
s = Image.new("RGB", (W, H), (28, 30, 36)); d = ImageDraw.Draw(s)
d.text((pad, 30), "Posters, signs and boards · copy in Issac's voice (Graphy 2)", font=font("title", 52), fill=(240, 236, 228))
y = 110
for row, h in zip(rows, rh):
    x = pad
    for f in row:
        im = Image.open(os.path.join(P, f)).convert("RGBA"); im.thumbnail((1250 if im.width > 1.9 * im.height else 2000, h))
        if x + im.width > W - pad: im.thumbnail((W - pad - x, h))
        s.paste(im, (x, y), im); d.text((x, y + h + 8), f, font=font("ui", 22), fill=(170, 172, 180)); x += im.width + pad
    y += h + 60
s.save(os.path.join(P, "CONTACT_SHEET.png")); print("WROTE CONTACT_SHEET.png", s.size)
