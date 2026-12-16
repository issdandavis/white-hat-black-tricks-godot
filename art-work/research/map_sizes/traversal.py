"""Traversal-time math for GAME_MAP_SIZES_DEC9.md. Edge = straight line across a square; diagonal = edge*sqrt2."""
import math, json
SPEEDS = [  # name, m/s, note
 ("Walk (1.5 m/s)", 1.5),("Jog (3.3 m/s)", 3.3),("Sprint (5.2 m/s)", 5.2),
 ("Skate low (7 m/s)", 7.0),("Skate mid (8 m/s)", 8.0),("Skate high (9 m/s)", 9.0),
 ("Horse 25 km/h", 25/3.6),("Car 50 km/h", 50/3.6),("Car 100 km/h", 100/3.6),("Car 203 km/h (Adder top)", 203.18/3.6)]
def mmss(s):
    s=round(s); return f"{s//60}:{s%60:02d}"
out={}
for km in (1,2,3):
    out[km]={}
    for n,v in SPEEDS:
        out[km][n]={"edge_s":km*1000/v,"diag_s":km*1000*math.sqrt(2)/v}
json.dump(out,open("traversal.json","w"),indent=1)
print("| Speed | m/s | 1 km | 2 km | 3 km | 3 km diagonal (4.24 km) |\n|---|---|---|---|---|---|")
for n,v in SPEEDS:
    print(f"| {n} | {v:.2f} | "+" | ".join(mmss(out[k][n]['edge_s']) for k in (1,2,3))+f" | {mmss(out[3][n]['diag_s'])} |")
print()
trail=1341
for n,v in SPEEDS[:6]: print("trail 1341 m",n,mmss(trail/v))
# area equivalents
for n,a in [("Firewatch 0.5x0.5 mi",(0.5*1.609344)**2),("Skyrim grid",119*94*57.6**2/1e6),("Skyrim 11186 cells m2",57.6**2),("kit bounds",(2.048)**2),("SA bounds",36.0),("GTA3 bounds",(1540+2300)*(3800)/1e6),("PZ B41 tiles->km2 @1m",255674100/1e6)]:
    print(n,round(a,3))
# POI counts
print("POIs for spacing s (square grid, 1/s^2):")
for s in (60,100,150,250,400):
    print(s,"m ->",round(1e6/s**2,1),"per km2;","4 km2:",round(4e6/s**2),"9 km2:",round(9e6/s**2),"0.4 km2:",round(0.4e6/s**2))
# seconds between POIs at each gait for spacing s
for s in (100,150,250):
    print("spacing",s,{n:round(s/v) for n,v in SPEEDS[:6]})
