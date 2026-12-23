import numpy as np, sys
sys.path.insert(0,'.')
from PIL import Image, ImageDraw
from solve2 import Samples
from fastlayer import SkinLayer
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
invB,VW,TW=weld(V,T)
W=600
def proj(pts,h,v,ctr,R):
    return np.stack([(pts[:,h]-ctr[h]+R)/(2*R)*W, W-(pts[:,v]-ctr[v]+R)/(2*R)*W],1)
out=Image.new('RGB',(3*W,2*W),'white')
hv=VW[L.lab==0]
for row,c in enumerate(['Jules_Hoodie','Jules_Jeans']):
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    SP=Samples(C,TC,2); P=SP.points(C)
    s=L.signed(P,method='rim')[0]
    ins=P[s<0]
    for col,(h,v,name) in enumerate([(0,2,'front x-z'),(1,2,'side y-z'),(0,1,'top x-y')]):
        im=Image.new('RGB',(W,W),'white'); dr=ImageDraw.Draw(im)
        ctr=np.array([-0.16,0.02,0.96]); R=0.11
        for pts,colr,sz in [(C,(120,120,255),1),(hv,(255,170,60),1),(ins,(255,0,0),3)]:
            q=proj(pts,h,v,ctr,R)
            for x,y in q:
                if 0<=x<W and 0<=y<W: dr.ellipse([x-sz,y-sz,x+sz,y+sz],fill=colr)
        dr.text((5,5),c+' '+name+' blue=cloth orange=left arm/hand red=cloth samples inside hand',fill='black')
        out.paste(im,(col*W,row*W))
out.save('renders/dbg_v37_proj.png')
