import math, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

BG="#14181d"; FG="#e9edf1"; DIM="#9aa5b1"; GRID="#2a323b"
C={"hub":"#b58cf0","mid":"#6fcf8a","veh":"#f07a6a","ours":"#ffb02e"}
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":FG,"axes.labelcolor":FG,"xtick.color":DIM,"ytick.color":DIM})

fig=plt.figure(figsize=(22,18.5),dpi=140,facecolor=BG)
fig.text(0.03,0.986,"White Hat, Black Tricks: real map footprints to scale, and how long it takes to cross them",fontsize=25,fontweight="bold",va="top")
fig.text(0.03,0.962,"All squares below use ONE scale. Other games are drawn as equal-area squares (their real outlines differ); our two boxes are true squares.\n"
         "Tags:  V = engine, official or real-world figure   R = press or community measurement   U = contested.  Colour: purple = dense on-foot hub, green = on-foot/horse world, red = vehicle world, gold = ours.",
         fontsize=12.5,color=DIM,va="top",linespacing=1.5)

# ---------- Panel A ----------
ax=fig.add_axes([0.02,0.345,0.96,0.56]); ax.set_facecolor(BG)
for sp in ax.spines.values(): sp.set_visible(False)
ax.set_xticks([]); ax.set_yticks([]); ax.set_aspect("equal")
row1=[("GTA V (land)",49.8,"veh","R"),("GTA San Andreas",32.6,"veh","R"),("Skyrim (playable)",25.4,"mid","R"),
      ("KCD 2 (both maps)",21.5,"mid","R"),("KCD 1",16.8,"mid","R")]
row2=[("OURS: 2 x 2 km kit",4.0,"ours","V"),("GTA III",4.4,"veh","R"),("GTA IV (some say 16.1)",8.1,"veh","R/U"),("OURS: 3 x 3 km proposal",9.0,"ours","V"),
      ("Firewatch (0.5 x 0.5 mi)",0.647,"mid","R"),("Kabukicho, Tokyo (real model of Kamurocho)",0.35,"hub","V"),("Novigrad (Witcher 3)",0.26,"hub","R")]
GAP=0.55
GAP2=1.5
def draw(items,y0,gap=0.55):
    x=0.0; out=[]
    for nm,a,t,tag in items:
        s_=math.sqrt(a); col=C[t]; o=(t=="ours")
        ax.add_patch(Rectangle((x,y0),s_,s_,fill=o,facecolor=col+"30" if o else "none",edgecolor=col,lw=3.4 if o else 2,
                               ls=(0,(5,3)) if tag=="R/U" else "-",zorder=3))
        out.append((nm,a,t,tag,x,s_)); x+=s_+gap
    return out
Y1=5.9; Y2=0.6
b1=draw(row1,Y1); b2=draw(row2,Y2,GAP2)
for nm,a,t,tag,x,s_ in b1+b2[:4]:
    col=C[t]; y0=Y1 if (nm,a,t,tag,x,s_) in b1 else Y2
    ax.text(x+s_/2,y0+s_+0.25,f"{nm}\n{a:g} km2  [{tag}]\n{s_:.2f} km side",ha="center",va="bottom",color=col,fontsize=13,
            fontweight="bold" if t=="ours" else "normal",linespacing=1.35)
# tiny ones: leader lines to a label stack on the right
lx=b2[-1][4]+b2[-1][5]+1.8
for i,(nm,a,t,tag,x,s_) in enumerate(b2[4:]):
    col=C[t]; ty=Y2+0.1+(2-i)*1.75
    ax.annotate(f"{nm}\n{a:g} km2 | {s_:.2f} km side [{tag}]",xy=(x+s_,Y2+s_/2),xytext=(lx+ (2-i)*0.0,ty+0.0),ha="left",va="bottom",color=col,fontsize=13,
                linespacing=1.35,arrowprops=dict(arrowstyle="-",color=col,lw=1.2,shrinkA=3,shrinkB=0))
ax.text(4.2,-0.6,"Not drawn (no published area, or unit unknown): Yakuza / Bully / Shenmue / Fable 2 hubs, and Project Zomboid (tile size in metres unpublished).\n"
        "Skyrim's full grid is 37.1 km2, about a quarter unreachable, so the playable figure is drawn. Row 1 and row 2 share the same scale.",color=DIM,fontsize=11.5,va="center",linespacing=1.6)
ax.plot([0,1],[-0.55,-0.55],color=FG,lw=4); ax.text(1.2,-0.55,"1 km",color=FG,fontsize=13,va="center")
ax.plot([0,0],[-0.8,-0.3],color=FG,lw=2); ax.plot([1,1],[-0.8,-0.3],color=FG,lw=2)
ax.plot([-0.3,29.9],[5.3,5.3],color=GRID,lw=1)
ax.set_xlim(-0.3,29.9); ax.set_ylim(-1.6,14.5)
fig.text(0.03,0.918,"A.  Footprints at one scale (big worlds on top; ours and the small ones below)",fontsize=17,fontweight="bold",va="top")

# ---------- Panel C ----------
speeds=[("Walk 1.5 m/s",1.5,"#8ec5ff"),("Jog 3.3 m/s",3.3,"#5aa9f0"),("Sprint 5.2 m/s",5.2,"#2f7fd1"),("Skateboard 8 m/s",8.0,C["ours"]),
        ("Horse 25 km/h",25/3.6,"#6fcf8a"),("Car 50 km/h",50/3.6,"#f4a09a"),("Car 100 km/h",100/3.6,"#f07a6a")]
axC=fig.add_axes([0.115,0.06,0.30,0.265]); axC.set_facecolor(BG)
axC.set_title("B.  Minutes to cross a square, edge to edge",fontsize=16,loc="left",fontweight="bold",pad=26,x=-0.3)
def mmss(sec): sec=round(sec); return f"{sec//60}:{sec%60:02d}"
ypos=0; yt=[]; yl=[]
for d in (1,2,3):
    axC.text(0.2,ypos-0.15,f"{d} x {d} km  ({d*d} km2)",fontsize=13,fontweight="bold",color=C["ours"] if d>1 else FG,va="bottom"); ypos+=1.0
    for nm,v,col in speeds:
        t=d*1000/v/60
        axC.barh(ypos,t,height=0.78,color=col,zorder=3)
        if nm.startswith("Skate"):
            lo=d*1000/9/60; hi=d*1000/7/60
            axC.plot([lo,hi],[ypos,ypos],color="#fff",lw=2,zorder=5)
            for xx in (lo,hi): axC.plot([xx,xx],[ypos-.22,ypos+.22],color="#fff",lw=2,zorder=5)
            axC.text(max(hi,t)+0.5,ypos,f"{mmss(d*1000/8)}  ({mmss(d*1000/9)} to {mmss(d*1000/7)})",va="center",fontsize=10.5,zorder=7,bbox=dict(fc=BG,ec="none",pad=1.2))
        else: axC.text(t+0.5,ypos,mmss(d*1000/v),va="center",fontsize=10.5,zorder=7,bbox=dict(fc=BG,ec="none",pad=1.2))
        yt.append(ypos); yl.append(nm); ypos+=1
    ypos+=0.7
axC.set_yticks(yt); axC.set_yticklabels(yl,fontsize=10.5); axC.set_ylim(ypos-0.7,-0.5); axC.set_xlim(0,42)
axC.set_xlabel("minutes (mm:ss on each bar; white whisker = skate 7 to 9 m/s)",fontsize=10.5)
axC.xaxis.grid(True,color=GRID,lw=.7,zorder=0); axC.tick_params(axis="x",labelsize=10.5)
for s in axC.spines.values(): s.set_visible(False)
axC.axvline(15,color="#fff",lw=1.1,ls=(0,(4,4)),zorder=4)
axC.text(15.4,ypos-1.0,"15 min",fontsize=10.5,color=DIM,va="bottom")

# ---------- Panel D ----------
fig.text(0.50,0.318,"C.  Measured end-to-end crossings elsewhere [R]",fontsize=16,fontweight="bold",va="top")
rows=[("Yakuza 0, Kamurocho (run)","2:36"),("Shenmue (walk)","6:14"),("Bully, Bullworth (run | bike)","7:48 | 2:52"),
      ("Firewatch (walk)","13:39"),("GTA V, speeding coast to coast (car)","about 6 min")]
for i,(a,b) in enumerate(rows):
    yy=0.283-i*0.0245
    fig.text(0.505,yy,a,fontsize=13,va="top"); fig.text(0.70,yy,b,fontsize=13,va="top",color=C["ours"] if i in(1,3) else FG)
fig.text(0.50,0.152,"What it means for us",fontsize=16,fontweight="bold",va="top",color=C["ours"])
msg=("2 km edge to edge: 22 min walking, 10 min jogging, 6.5 min sprinting, about 4 min on the board.\n"
     "A 10 min jog is close to Firewatch's 13:39 walk. A 4 min board ride sits between Bully's bike (2:52) and run (7:48).\n"
     "3 km is 33 / 15 / 9.5 / 6 min: fine on a board, heavy on foot at 1.5 m/s.\n"
     "Pick: 2 x 2 km playable + a 1 km non-walkable backdrop ring. Details in the doc.")
fig.text(0.505,0.125,msg,fontsize=13,va="top",linespacing=1.45)
fig.text(0.03,0.010,"Sources: see GAME_MAP_SIZES_DEC9.md (MLA Works Cited). Few studios publish areas, so most numbers are press or fan measurements; the doc says which. Our speeds: godot_slice player.gd (walk 1.5, jog 3.3, sprint 5.2; push max 8.5).",
         fontsize=11,color=DIM)
fig.savefig("../map_sizes_comparison.png",facecolor=BG)
print("ok")
