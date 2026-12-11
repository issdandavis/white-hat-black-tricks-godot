"""Generic UI icons (48x48 viewBox, 4 px round stroke, recolourable). Also written to ui/controls/glyphs/svg/icon_*.svg."""
import math, io, os, cairosvg
from PIL import Image
from tokens import OUT, C
def _gear(cx=24, cy=24, ro=17, ri=12.5, teeth=8):
    pts = []
    for i in range(teeth):
        a0 = 2 * math.pi * i / teeth
        for da, r in ((-0.20, ri), (-0.12, ro), (0.12, ro), (0.20, ri)):
            a = a0 + da * 2 * math.pi / teeth * 1.2; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return "M" + " L".join("%.1f %.1f" % p for p in pts) + " Z"
ICONS = {
    "bubble": '<path d="M10 9 H38 Q42 9 42 13 V28 Q42 32 38 32 H25 L14 41 V32 H10 Q6 32 6 28 V13 Q6 9 10 9 Z" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/>',
    "cog": f'<path d="{_gear()}" fill="none" stroke="{{c}}" stroke-width="3.5" stroke-linejoin="round"/><circle cx="24" cy="24" r="5.5" fill="none" stroke="{{c}}" stroke-width="3.5"/>',
    "grab": '<path d="M24 5 V27 M15 19 L24 28 L33 19" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/><path d="M8 31 V40 H40 V31" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "chair": '<path d="M15 6 V41 M15 26 H36 V41 M15 16 H23" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "door": '<path d="M10 6 H32 V42 H10 Z" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/><circle cx="26.5" cy="25" r="2.3" fill="{c}"/><path d="M36 24 H45 M41 19 L46 24 L41 29" fill="none" stroke="{c}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>',
    "diamond": '<path d="M24 3 L43 24 L24 45 L5 24 Z" fill="none" stroke="{c}" stroke-width="4" stroke-linejoin="round"/><path d="M24 14 L33 24 L24 34 L15 24 Z" fill="{c}"/>',
    "lock": '<rect x="10" y="22" width="28" height="20" rx="4" fill="none" stroke="{c}" stroke-width="4"/><path d="M16 22 V16 A8 8 0 0 1 32 16 V22" fill="none" stroke="{c}" stroke-width="4"/>',
    "keyboard": '<rect x="3" y="11" width="42" height="26" rx="5" fill="none" stroke="{c}" stroke-width="3.5"/><path d="M10 19 H12 M17 19 H19 M24 19 H26 M31 19 H33 M38 19 H38.5 M10 25 H12 M17 25 H19 M24 25 H26 M31 25 H33 M38 25 H38.5 M14 31 H34" stroke="{c}" stroke-width="3.5" stroke-linecap="round"/>',
    "gamepad": '<path d="M13 12 H35 Q42 12 44 22 L46 33 Q47 40 41 40 Q37 40 34 35 L32 33 H16 L14 35 Q11 40 7 40 Q1 40 2 33 L4 22 Q6 12 13 12 Z" fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round"/><path d="M12 20 V28 M8 24 H16" stroke="{c}" stroke-width="3.5" stroke-linecap="round"/><circle cx="34" cy="22" r="2" fill="{c}"/><circle cx="38.5" cy="26.5" r="2" fill="{c}"/>',
    "phone": '<rect x="13" y="3" width="22" height="42" rx="5" fill="none" stroke="{c}" stroke-width="3.5"/><path d="M21 39 H27" stroke="{c}" stroke-width="3.5" stroke-linecap="round"/>',
    "reset": '<path d="M38 24 A14 14 0 1 1 33 13" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/><path d="M34 5 V14 H25" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "plus": '<path d="M24 9 V39 M9 24 H39" stroke="{c}" stroke-width="4.5" stroke-linecap="round"/>',
    "check": '<path d="M9 25 L20 35 L39 13" fill="none" stroke="{c}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
    "swap": '<path d="M8 17 H38 M31 10 L38 17 L31 24 M40 31 H10 M17 24 L10 31 L17 38" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    "pause": '<rect x="12" y="9" width="8" height="30" rx="2.5" fill="{c}"/><rect x="28" y="9" width="8" height="30" rx="2.5" fill="{c}"/>',
    "board": '<rect x="4" y="19" width="40" height="8" rx="4" fill="none" stroke="{c}" stroke-width="3.5"/><circle cx="12" cy="35" r="4" fill="none" stroke="{c}" stroke-width="3.5"/><circle cx="36" cy="35" r="4" fill="none" stroke="{c}" stroke-width="3.5"/>',
    "map": '<path d="M5 12 L17 7 L31 12 L43 7 V36 L31 41 L17 36 L5 41 Z M17 7 V36 M31 12 V41" fill="none" stroke="{c}" stroke-width="3.5" stroke-linejoin="round"/>',
    "smile": '<circle cx="24" cy="24" r="18" fill="none" stroke="{c}" stroke-width="4"/><path d="M15 28 Q24 38 33 28" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round"/><circle cx="18" cy="19" r="2.3" fill="{c}"/><circle cx="30" cy="19" r="2.3" fill="{c}"/>',
}
def icon_svg(name, color, size=48): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 48 48"><title>icon_{name}</title>{ICONS[name].replace("{c}", color)}</svg>'
def icon_img(name, color, px):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=icon_svg(name, color).encode(), output_width=px, output_height=px))).convert("RGBA")
def write_all():
    for n in ICONS:
        s = icon_svg(n, C["ink"]); open(f"{OUT}/glyphs/svg/icon_{n}.svg", "w").write(s)
        for sc, d in ((1, "1x"), (2, "2x")): cairosvg.svg2png(bytestring=s.encode(), write_to=f"{OUT}/glyphs/png/{d}/icon_{n}.png", scale=sc)
if __name__ == "__main__": write_all(); print("ICONS", len(ICONS))
