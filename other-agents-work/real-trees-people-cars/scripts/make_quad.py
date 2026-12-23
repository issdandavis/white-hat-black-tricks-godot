#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont

R = "/workspace/real-trees-people-cars/renders"
panels = [
    (f"{R}/panel1_trees.png",             "1. REALISTIC BRANCHING PNW TREES (Douglas Fir • Cherry Blossom • Coastal Maple)"),
    (f"{R}/panel2_people.png",            "2. DETAILED EVERYDAY PEOPLE (Sculpted Faces • Layered PNW Gear • 23-Bone Rig)"),
    (f"{R}/panel3_cars.png",              "3. REAL COASTAL VEHICLES (Compact Sedan • Coastal Pickup • Sport Coupe)"),
    (f"{R}/panel4_integrated_street.png", "4. INTEGRATED HARBOR END SKATEPARK (Golden Hour • Forward+ AgX)"),
]

W, H = 1920, 1080
pw, ph = W // 2, H // 2
canvas = Image.new("RGB", (W, H), (18, 20, 24))
draw = ImageDraw.Draw(canvas)
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
except Exception:
    font = ImageFont.load_default()

coords = [(0, 0), (pw, 0), (0, ph), (pw, ph)]
for (path, label), (x, y) in zip(panels, coords):
    im = Image.open(path).convert("RGB").resize((pw, ph), Image.Resampling.LANCZOS)
    canvas.paste(im, (x, y))
    # Subtle dark pill banner at bottom of each panel
    draw.rectangle([x + 12, y + ph - 40, x + pw - 12, y + ph - 10], fill=(16, 18, 24))
    draw.text((x + 24, y + ph - 36), label, fill=(242, 238, 228), font=font)

# Crisp divider crosshairs
draw.line([(pw, 0), (pw, H)], fill=(235, 225, 205), width=3)
draw.line([(0, ph), (W, ph)], fill=(235, 225, 205), width=3)

out = f"{R}/render_trees_people_cars_quad.png"
canvas.save(out)
print("Saved", out)
