"""Krita stage of the paint-over: pack md_paint's layer split into an OpenRaster stack and let Krita (headless, under Xvfb)
composite and export it. Also saves a .kra so the panel can be opened and hand-painted in Krita.
usage: python3 md_krita.py <out_name> [dest_png] [dest_kra]
Stack, bottom -> top:  sky (hidden, reference) | paint | HAND PAINT (empty, for a human) | lines | light (Addition) | finish (Multiply) | grain_lift (Addition) | char_mask (hidden)
Krita: /workspace/gamedev/bin/krita (6.0.5, extracted AppImage, free software, GPL)."""
import os, sys, zipfile, subprocess, shutil, tempfile
from PIL import Image
W_ = "/workspace/cs_moving_day_work"; L = f"{W_}/layers"
KRITA = "/workspace/gamedev/bin/krita"

def build_ora(outn, path):
    base = Image.open(f"{L}/{outn}_k_paint.png"); w, h = base.size
    stack = [  # top first (OpenRaster order)
        ("char_mask", f"{outn}_k_charmask.png", "svg:src-over", "hidden", 1.0),
        ("grain_lift", f"{outn}_k_lift.png", "svg:plus", "visible", 1.0),
        ("finish (vignette + paper)", f"{outn}_k_finish.png", "svg:multiply", "visible", 1.0),
        ("light (glow, shafts)", f"{outn}_k_light.png", "svg:plus", "visible", 1.0),
        ("lines", f"{outn}_k_lines.png", "svg:src-over", "visible", 1.0),
        ("HAND PAINT here", None, "svg:src-over", "visible", 1.0),
        ("paint (flat + gradient, accents)", f"{outn}_k_paint.png", "svg:src-over", "visible", 1.0),
        ("sky (reference)", f"{outn}_sky.png", "svg:src-over", "hidden", 1.0),
    ]
    z = zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED)
    z.writestr(zipfile.ZipInfo("mimetype"), "image/openraster", compress_type=zipfile.ZIP_STORED)
    xml = [f'<?xml version="1.0" encoding="UTF-8"?>\n<image version="0.0.5" w="{w}" h="{h}" xres="72" yres="72"><stack>']
    tmp = tempfile.mkdtemp()
    for i, (name, fn, op, vis, opa) in enumerate(stack):
        src = f"data/layer{i}.png"
        if fn is None:
            Image.new("RGBA", (w, h), (0, 0, 0, 0)).save(f"{tmp}/empty.png"); z.write(f"{tmp}/empty.png", src)
        elif os.path.exists(f"{L}/{fn}"):
            z.write(f"{L}/{fn}", src)
        else:
            continue
        xml.append(f'<layer name="{name}" src="{src}" composite-op="{op}" visibility="{vis}" opacity="{opa}" x="0" y="0"/>')
    xml.append("</stack></image>")
    z.writestr("stack.xml", "\n".join(xml))
    th = base.copy(); th.thumbnail((256, 256)); th.save(f"{tmp}/t.png"); z.write(f"{tmp}/t.png", "Thumbnails/thumbnail.png")
    base.save(f"{tmp}/m.png"); z.write(f"{tmp}/m.png", "mergedimage.png"); z.close(); shutil.rmtree(tmp)
    return path

def krita_export(src, dst):
    r = subprocess.run(["xvfb-run", "-a", KRITA, "--export", "--export-filename", dst, src], capture_output=True, text=True, timeout=600)
    if not os.path.exists(dst): raise RuntimeError("krita export failed: " + r.stderr[-800:])
    return dst

def run(outn, dest_png=None, dest_kra=None):
    os.makedirs(f"{W_}/krita", exist_ok=True)
    ora = build_ora(outn, f"{W_}/krita/{outn}.ora")
    png = krita_export(ora, dest_png or f"{W_}/krita/{outn}_krita.png")
    if dest_kra: krita_export(ora, dest_kra)
    print("KRITA", outn, png, dest_kra or "")
    return png

if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None, sys.argv[3] if len(sys.argv) > 3 else None)
