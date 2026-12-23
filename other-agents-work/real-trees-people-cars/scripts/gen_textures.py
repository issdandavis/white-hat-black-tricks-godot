#!/usr/bin/env python3
"""
Generate high-res 1024x1024 RGBA alpha-cutout foliage bough textures (albedo + normal + roughness)
and everyday garment / vehicle PBR textures for Harbor End Skatepark.
100% original procedural art via Pillow + NumPy.
"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = "/workspace/real-trees-people-cars/textures"
os.makedirs(OUT, exist_ok=True)


def make_normal_from_height(h: np.ndarray, strength: float = 3.0) -> Image.Image:
    """Convert 2D float heightmap [0..1] to OpenGL tangent-space normal map."""
    gx = np.zeros_like(h)
    gy = np.zeros_like(h)
    gx[:, 1:-1] = (h[:, 2:] - h[:, :-2]) * 0.5 * strength
    gy[1:-1, :] = (h[2:, :] - h[:-2, :]) * 0.5 * strength
    nx = -gx
    ny = gy  # OpenGL +Y up
    nz = np.ones_like(h)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
    rgb = np.stack([
        np.clip((nx / norm * 0.5 + 0.5) * 255, 0, 255),
        np.clip((ny / norm * 0.5 + 0.5) * 255, 0, 255),
        np.clip((nz / norm * 0.5 + 0.5) * 255, 0, 255),
    ], axis=-1).astype(np.uint8)
    return Image.fromarray(rgb, "RGB")


def bleed_rgb_into_transparent(rgba_img: Image.Image, passes: int = 10) -> Image.Image:
    """Dilate RGB colors outward into alpha=0 pixels so mipmaps never get dark/white fringes."""
    arr = np.array(rgba_img, dtype=np.uint8)
    rgb = arr[:, :, :3].copy()
    alpha = arr[:, :, 3]
    mask = alpha > 20
    for _ in range(passes):
        new_rgb = rgb.copy()
        new_mask = mask.copy()
        for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            shifted_m = np.roll(np.roll(mask, dy, axis=0), dx, axis=1)
            shifted_c = np.roll(np.roll(rgb, dy, axis=0), dx, axis=1)
            fill = (~new_mask) & shifted_m
            new_rgb[fill] = shifted_c[fill]
            new_mask |= fill
        rgb, mask = new_rgb, new_mask
    out = np.dstack([rgb, alpha])
    return Image.fromarray(out, "RGBA")


def build_douglas_fir_bough():
    """1024x1024 realistic PNW Douglas Fir needle bough spray (woody shoots + radiating needles)."""
    S = 1024
    rng = random.Random(42)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Stem base at bottom center (512, 995) reaching up to (512, 70)
    def draw_needle_shoot(x0, y0, angle, length, width_base, depth=0):
        steps = int(length / 5.0)
        pts = []
        cx, cy = x0, y0
        ang = angle
        for i in range(steps + 1):
            t = i / max(1, steps)
            ang += rng.uniform(-0.025, 0.025)
            pts.append((cx, cy, ang, t))
            cx += math.cos(ang) * (length / max(1, steps))
            cy += math.sin(ang) * (length / max(1, steps))

        # Draw needles first (back layer darker spruce, then mid, then bright fresh tips)
        for layer in range(3):
            for idx in range(2, len(pts)):
                px, py, pang, t = pts[idx]
                needle_len = (42.0 if depth == 0 else 30.0) * (1.0 - 0.55 * t) * rng.uniform(0.75, 1.25)
                for side in (-1, 1):
                    # 2-3 needles per side per step
                    for _ in range(2):
                        spread = side * rng.uniform(0.45, 1.15)
                        nang = pang + spread
                        nx = px + math.cos(nang) * needle_len
                        ny = py + math.sin(nang) * needle_len
                        if layer == 0:
                            col = (rng.randint(18, 30), rng.randint(44, 62), rng.randint(24, 36), 255)
                            w = 4
                        elif layer == 1:
                            col = (rng.randint(28, 46), rng.randint(68, 94), rng.randint(34, 48), 255)
                            w = 3
                        else:
                            # Fresh spring/coastal green highlights toward outer tips
                            tip_boost = int(28 * t)
                            col = (rng.randint(42, 66) + tip_boost, rng.randint(90, 122) + tip_boost, rng.randint(40, 58), 255)
                            w = 2
                        draw.line([(px, py), (nx, ny)], fill=col, width=w)

        # Draw woody reddish-brown twig core on top of back needles
        for i in range(len(pts) - 1):
            t = pts[i][3]
            w = max(2, int(width_base * (1.0 - 0.72 * t)))
            col = (rng.randint(66, 86), rng.randint(44, 58), rng.randint(28, 38), 255)
            draw.line([(pts[i][0], pts[i][1]), (pts[i+1][0], pts[i+1][1])], fill=col, width=w)

        return pts

    # Central main shoot
    main_pts = draw_needle_shoot(S * 0.5, S * 0.96, -math.pi * 0.5, S * 0.85, 14, depth=0)

    # 12 feathered lateral shoots branching outward & slightly upward
    lateral_fracs = [0.14, 0.21, 0.29, 0.37, 0.46, 0.55, 0.64, 0.73, 0.81, 0.88]
    for idx_f, frac in enumerate(lateral_fracs):
        pi = min(len(main_pts) - 1, int(frac * len(main_pts)))
        px, py, pang, _ = main_pts[pi]
        # Wider at bottom-middle, tapering to conical tip at top
        env = math.sin(min(1.0, (frac - 0.05) * 1.05) * math.pi)
        base_len = (160 + 250 * env) * rng.uniform(0.85, 1.12)
        for side in (-1, 1):
            ang = pang + side * rng.uniform(0.55, 0.92)
            sub_pts = draw_needle_shoot(px, py, ang, base_len, 8, depth=1)
            # Sub-twigs on larger lower/mid branches
            if base_len > 220:
                for sf in (0.35, 0.65):
                    spi = min(len(sub_pts) - 1, int(sf * len(sub_pts)))
                    spx, spy, spang, _ = sub_pts[spi]
                    for sside in (-1, 1):
                        draw_needle_shoot(spx, spy, spang + sside * rng.uniform(0.5, 0.85), base_len * 0.38, 4, depth=2)

    img = bleed_rgb_into_transparent(img, passes=12)
    img.save(os.path.join(OUT, "douglas_fir_bough_rgba.png"))

    # Normal & roughness from luminance + alpha
    arr = np.array(img, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    h = lum * arr[:, :, 3]
    make_normal_from_height(h, strength=4.5).save(os.path.join(OUT, "douglas_fir_bough_normal.png"))
    rough = np.clip((0.78 - 0.22 * lum) * 255, 90, 230).astype(np.uint8)
    Image.fromarray(rough, "L").save(os.path.join(OUT, "douglas_fir_bough_rough.png"))
    print("Saved douglas_fir_bough_rgba.png")


def draw_cherry_blossom(draw, cx, cy, r, rng):
    """Draw a delicate 5-petal cherry blossom with soft pink gradient and warm stamen center."""
    rot = rng.uniform(0, math.tau)
    # 5 outer petals
    for k in range(5):
        a = rot + k * (math.tau / 5.0)
        px = cx + math.cos(a) * r * 0.58
        py = cy + math.sin(a) * r * 0.58
        pr = r * rng.uniform(0.46, 0.54)
        # Soft pale pink / ivory white petal
        c_val = rng.randint(235, 254)
        col = (c_val, rng.randint(196, 224), rng.randint(212, 236), 255)
        draw.ellipse([px - pr, py - pr, px + pr, py + pr], fill=col)
        # Subtle inner blush
        ix = cx + math.cos(a) * r * 0.34
        iy = cy + math.sin(a) * r * 0.34
        ir = r * 0.24
        draw.ellipse([ix - ir, iy - ir, ix + ir, iy + ir], fill=(242, 168, 192, 255))
    # Tiny dark-pink + golden stamen center
    cr = max(2, r * 0.18)
    draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(195, 92, 128, 255))
    for k in range(5):
        a = rot + k * (math.tau / 5.0) + 0.3
        sx = cx + math.cos(a) * r * 0.25
        sy = cy + math.sin(a) * r * 0.25
        draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(248, 215, 118, 255))


def draw_leaf(draw, x, y, ang, length, width, col, vein_col):
    """Draw a pointed serrated/elliptical leaf with central midrib."""
    ca, sa = math.cos(ang), math.sin(ang)
    nx, ny = -sa, ca
    pts = [
        (x, y),
        (x + ca * length * 0.32 + nx * width * 0.55, y + sa * length * 0.32 + ny * width * 0.55),
        (x + ca * length * 0.68 + nx * width * 0.42, y + sa * length * 0.68 + ny * width * 0.42),
        (x + ca * length, y + sa * length),
        (x + ca * length * 0.68 - nx * width * 0.42, y + sa * length * 0.68 - ny * width * 0.42),
        (x + ca * length * 0.32 - nx * width * 0.55, y + sa * length * 0.32 - ny * width * 0.55),
    ]
    draw.polygon(pts, fill=col)
    draw.line([(x, y), (x + ca * length * 0.88, y + sa * length * 0.88)], fill=vein_col, width=2)


def build_blossom_branch():
    """1024x1024 airy cherry blossom branch spray with dark twigs, pink/white 5-petal flowers, and green leaves."""
    S = 1024
    rng = random.Random(108)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    twig_nodes = []

    def draw_twig(x0, y0, angle, length, width, depth=0):
        steps = max(6, int(length / 26))
        cx, cy = x0, y0
        ang = angle
        pts = [(cx, cy)]
        for i in range(steps):
            ang += rng.uniform(-0.14, 0.14)
            cx += math.cos(ang) * (length / steps)
            cy += math.sin(ang) * (length / steps)
            pts.append((cx, cy))
            t = (i + 1) / steps
            w = max(2, int(width * (1.0 - 0.65 * t)))
            draw.line([pts[-2], pts[-1]], fill=(68, 46, 42, 255), width=w)
            if t > 0.25:
                twig_nodes.append((cx, cy, ang, depth))
            if depth < 2 and i in (steps // 3, (2 * steps) // 3):
                for side in (-1, 1):
                    if rng.random() < 0.78:
                        draw_twig(cx, cy, ang + side * rng.uniform(0.45, 0.85), length * rng.uniform(0.45, 0.65), max(3, int(width * 0.6)), depth + 1)

    draw_twig(S * 0.5, S * 0.96, -math.pi * 0.5, S * 0.80, 15, depth=0)

    # Young fresh green leaves tucked around twigs
    for (x, y, ang, d) in twig_nodes:
        if rng.random() < 0.55:
            side = rng.choice([-1, 1])
            l_ang = ang + side * rng.uniform(0.4, 1.3)
            col = (rng.randint(58, 92), rng.randint(118, 156), rng.randint(52, 76), 255)
            draw_leaf(draw, x, y, l_ang, rng.uniform(44, 74), rng.uniform(22, 36), col, (82, 148, 72, 255))

    # Airy clusters of individual 5-petal cherry blossoms (leaving real sky gaps!)
    for (x, y, ang, d) in twig_nodes:
        n_fl = rng.randint(1, 3) if d >= 1 else rng.randint(0, 2)
        for _ in range(n_fl):
            ox = x + rng.uniform(-42, 42)
            oy = y + rng.uniform(-42, 42)
            if 50 < ox < S - 50 and 50 < oy < S - 60:
                draw_cherry_blossom(draw, ox, oy, rng.uniform(20, 34), rng)

    img = bleed_rgb_into_transparent(img, passes=12)
    img.save(os.path.join(OUT, "blossom_branch_rgba.png"))

    arr = np.array(img, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    make_normal_from_height(lum * arr[:, :, 3], strength=3.5).save(os.path.join(OUT, "blossom_branch_normal.png"))
    rough = np.clip((0.70 - 0.15 * lum) * 255, 110, 215).astype(np.uint8)
    Image.fromarray(rough, "L").save(os.path.join(OUT, "blossom_branch_rough.png"))
    print("Saved blossom_branch_rgba.png")


def draw_maple_leaf(draw, cx, cy, size, ang, col, vein_col):
    """Draw a crisp 5-lobe PNW bigleaf/coastal maple leaf."""
    # 5 lobe angles relative to stem
    lobes = [(-1.35, 0.52), (-0.68, 0.86), (0.0, 1.0), (0.68, 0.86), (1.35, 0.52)]
    pts = [(cx, cy)]
    for i, (la, lr) in enumerate(lobes):
        a = ang + la
        tip = (cx + math.cos(a) * size * lr, cy + math.sin(a) * size * lr)
        # Left shoulder
        a_l = a - 0.22
        sh_l = (cx + math.cos(a_l) * size * lr * 0.68, cy + math.sin(a_l) * size * lr * 0.68)
        # Right shoulder
        a_r = a + 0.22
        sh_r = (cx + math.cos(a_r) * size * lr * 0.68, cy + math.sin(a_r) * size * lr * 0.68)
        pts.extend([sh_l, tip, sh_r])
        if i < len(lobes) - 1:
            a_mid = ang + 0.5 * (la + lobes[i+1][0])
            sinus = (cx + math.cos(a_mid) * size * 0.42, cy + math.sin(a_mid) * size * 0.42)
            pts.append(sinus)
    draw.polygon(pts, fill=col)
    for la, lr in lobes:
        a = ang + la
        draw.line([(cx, cy), (cx + math.cos(a) * size * lr * 0.82, cy + math.sin(a) * size * lr * 0.82)], fill=vein_col, width=2)


def build_coastal_maple_branch():
    """1024x1024 PNW deciduous coastal maple/alder foliage spray with rich green multi-lobe leaves."""
    S = 1024
    rng = random.Random(2026)
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    nodes = []
    def draw_twig(x0, y0, angle, length, width, depth=0):
        steps = max(6, int(length / 30))
        cx, cy = x0, y0
        ang = angle
        pts = [(cx, cy)]
        for i in range(steps):
            ang += rng.uniform(-0.12, 0.12)
            cx += math.cos(ang) * (length / steps)
            cy += math.sin(ang) * (length / steps)
            pts.append((cx, cy))
            t = (i + 1) / steps
            w = max(2, int(width * (1.0 - 0.65 * t)))
            draw.line([pts[-2], pts[-1]], fill=(72, 54, 38, 255), width=w)
            if t > 0.22:
                nodes.append((cx, cy, ang, depth))
            if depth < 2 and i in (steps // 3, (2 * steps) // 3):
                for side in (-1, 1):
                    draw_twig(cx, cy, ang + side * rng.uniform(0.5, 0.85), length * rng.uniform(0.45, 0.65), max(3, int(width * 0.6)), depth + 1)

    draw_twig(S * 0.5, S * 0.96, -math.pi * 0.5, S * 0.80, 14, depth=0)

    # Back darker shade leaves, then front sunlit leaves
    for layer in range(2):
        for (x, y, ang, d) in nodes:
            if rng.random() < (0.72 if layer == 0 else 0.58):
                ox = x + rng.uniform(-34, 34)
                oy = y + rng.uniform(-34, 34)
                if 75 < ox < S - 75 and 75 < oy < S - 80:
                    la = ang + rng.uniform(-1.3, 1.3)
                    sz = rng.uniform(54, 88)
                    if layer == 0:
                        col = (rng.randint(32, 54), rng.randint(82, 114), rng.randint(30, 48), 255)
                        vcol = (48, 108, 44, 255)
                    else:
                        col = (rng.randint(58, 92), rng.randint(122, 162), rng.randint(42, 64), 255)
                        vcol = (88, 152, 62, 255)
                    draw_maple_leaf(draw, ox, oy, sz, la, col, vcol)

    img = bleed_rgb_into_transparent(img, passes=12)
    img.save(os.path.join(OUT, "coastal_alder_maple_rgba.png"))

    arr = np.array(img, dtype=np.float32) / 255.0
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]
    make_normal_from_height(lum * arr[:, :, 3], strength=4.0).save(os.path.join(OUT, "coastal_alder_maple_normal.png"))
    rough = np.clip((0.68 - 0.18 * lum) * 255, 105, 215).astype(np.uint8)
    Image.fromarray(rough, "L").save(os.path.join(OUT, "coastal_alder_maple_rough.png"))
    print("Saved coastal_alder_maple_rgba.png")


def build_garment_and_vehicle_textures():
    """Generate crisp procedural flannel plaid, denim twill, ribbed knit, tire tread, and WA plates."""
    S = 512
    y, x = np.mgrid[0:S, 0:S]

    # 1. Red/Charcoal/Cream PNW Flannel Plaid
    twill = (((x + y) % 4) < 2).astype(np.float32) * 0.08
    px = (x % 64) / 64.0
    py = (y % 64) / 64.0
    r = np.full((S, S), 0.62, dtype=np.float32)
    g = np.full((S, S), 0.11, dtype=np.float32)
    b = np.full((S, S), 0.13, dtype=np.float32)
    dark_x = (px < 0.22) | ((px > 0.45) & (px < 0.55))
    dark_y = (py < 0.22) | ((py > 0.45) & (py < 0.55))
    cream_x = (px > 0.76) & (px < 0.80)
    cream_y = (py > 0.76) & (py < 0.80)
    for m in (dark_x, dark_y):
        r = np.where(m, r * 0.28, r)
        g = np.where(m, g * 0.35 + 0.04, g)
        b = np.where(m, b * 0.40 + 0.05, b)
    for m in (cream_x, cream_y):
        r = np.where(m, np.clip(r + 0.35, 0, 0.92), r)
        g = np.where(m, np.clip(g + 0.55, 0, 0.88), g)
        b = np.where(m, np.clip(b + 0.50, 0, 0.82), b)
    flannel = np.stack([
        np.clip((r + twill) * 255, 0, 255),
        np.clip((g + twill) * 255, 0, 255),
        np.clip((b + twill) * 255, 0, 255),
    ], axis=-1).astype(np.uint8)
    Image.fromarray(flannel, "RGB").save(os.path.join(OUT, "flannel_red_plaid_albedo.png"))
    make_normal_from_height(twill * 2.5, strength=2.5).save(os.path.join(OUT, "flannel_red_plaid_normal.png"))

    # 2. Indigo Denim Twill
    rng = np.random.default_rng(7)
    noise = rng.normal(0, 0.025, (S, S)).astype(np.float32)
    denim_twill = (((x + y * 2) % 6) < 3).astype(np.float32) * 0.07
    denim = np.stack([
        np.clip((0.15 + denim_twill + noise) * 255, 0, 255),
        np.clip((0.22 + denim_twill + noise) * 255, 0, 255),
        np.clip((0.34 + denim_twill * 1.2 + noise) * 255, 0, 255),
    ], axis=-1).astype(np.uint8)
    Image.fromarray(denim, "RGB").save(os.path.join(OUT, "denim_indigo_albedo.png"))
    make_normal_from_height(denim_twill * 3.0 + noise, strength=2.8).save(os.path.join(OUT, "denim_indigo_normal.png"))

    # 3. Tire Tread Normal Map
    tread_h = np.ones((S, S), dtype=np.float32)
    # Longitudinal rain grooves
    for gx in (130, 210, 302, 382):
        tread_h[:, gx-10:gx+10] = 0.15
    # Diagonal shoulder sipes
    for i in range(0, S, 32):
        for dy in range(10):
            yy = (i + dy) % S
            tread_h[yy, 0:115] = np.minimum(tread_h[yy, 0:115], 0.30)
            tread_h[yy, 397:S] = np.minimum(tread_h[yy, 397:S], 0.30)
    make_normal_from_height(tread_h, strength=5.0).save(os.path.join(OUT, "tire_tread_normal.png"))

    # 4. Stylized Coastal WA License Plate (original fictional "HARBOR STATE")
    pw, ph = 512, 256
    plate = Image.new("RGB", (pw, ph), (235, 240, 244))
    pd = ImageDraw.Draw(plate)
    # Faint misty mountain silhouette across top
    pd.polygon([(0, 120), (85, 65), (150, 95), (255, 38), (340, 88), (430, 58), (512, 110), (512, 0), (0, 0)], fill=(186, 206, 224))
    pd.rectangle([8, 8, pw - 9, ph - 9], outline=(32, 62, 108), width=6)
    try:
        font_lg = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 96)
        font_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 28)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()
    pd.text((135, 18), "PORT HARBOR", fill=(24, 52, 98), font=font_sm)
    pd.text((48, 86), "HBR 482", fill=(22, 46, 86), font=font_lg)
    pd.text((152, 206), "EVERGREEN COAST", fill=(42, 86, 56), font=font_sm)
    plate.save(os.path.join(OUT, "license_plate_wa.png"))
    print("Saved garment & vehicle textures")


if __name__ == "__main__":
    build_douglas_fir_bough()
    build_blossom_branch()
    build_coastal_maple_branch()
    build_garment_and_vehicle_textures()
    print("ALL_TEXTURES_OK")
