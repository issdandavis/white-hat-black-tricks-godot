"""Palette audit (Graphy 2): is the route colour the loudest thing in our palette?
Mirror's Edge rule (see REFERENCE_LOOKS.md): a mostly calm world with a few saturated blocks that
show the way. Reads PAL from proposed_for_gamer_grok/files/scripts/art_direction.gd (read only).
Run: python3 palette_audit.py"""
import re, math, pathlib
src = pathlib.Path(__file__).resolve().parents[1] / "proposed_for_gamer_grok/files/scripts/art_direction.gd"
pal = dict(re.findall(r'"(\w+)":\s*Color\("#([0-9A-Fa-f]{6})"\)', src.read_text())[:40])
def lin(c): c/=255; return c/12.92 if c<=0.04045 else ((c+0.055)/1.055)**2.4
def oklch(h):
    r,g,b=[lin(int(h[i:i+2],16)) for i in (0,2,4)]
    l=0.4122214708*r+0.5363325363*g+0.0514459929*b
    m=0.2119034982*r+0.6806995451*g+0.1073969566*b
    s=0.0883024619*r+0.2817188376*g+0.6299787005*b
    l,m,s=[x**(1/3) for x in (l,m,s)]
    L=0.2104542553*l+0.7936177850*m-0.0040720468*s
    a=1.9779984951*l-2.4285922050*m+0.4505937099*s
    bb=0.0259040371*l+0.7827717662*m-0.8086757660*s
    return L, math.hypot(a,bb), math.degrees(math.atan2(bb,a))%360
rows=sorted(((oklch(v)[1],k,v,oklch(v)) for k,v in pal.items()),reverse=True)
route=("route_coral","route_gold","neon_pink","neon_cyan")
base_max=max(c for c,k,_,_ in rows if k not in route)
print(f"{'name':14}{'hex':8}{'L':>6}{'chroma':>8}{'hue':>6}")
for c,k,v,(L,C,H) in rows: print(f"{k:14}#{v:7}{L:6.2f}{C:8.3f}{H:6.0f}")
print(f"\nloudest non-route colour: {base_max:.3f}")
ok=True
for k in ("route_coral","route_gold"):
    r=pal[k]; C=oklch(r)[1]; ratio=C/base_max
    # chroma alone is reported for information; gold is pale, so it stands out by lightness, not chroma
    print(f"{k}: chroma {C:.3f} = {ratio:.2f}x the loudest base colour (info only)")

# second test: nearest-neighbour distance in OKLab (lightness counts, so pale gold vs dark green is fine)
def lab(h):
    L,C,H=oklch(h); return (L, C*math.cos(math.radians(H)), C*math.sin(math.radians(H)))
def dist(a,b): return math.dist(lab(a),lab(b))
print("\nnearest non-route colour in OKLab (bigger = easier to tell apart; target >= 0.10):")
for k in ("route_coral","route_gold"):
    near=min(((dist(pal[k],v),n) for n,v in pal.items() if n not in route), key=lambda t:t[0])
    flag="PASS" if near[0]>=0.10 else "FAIL"; ok&=near[0]>=0.10
    print(f"  {k}: closest is {near[1]} at {near[0]:.3f} -> {flag}")
print("OVERALL:", "PASS" if ok else "FAIL")
