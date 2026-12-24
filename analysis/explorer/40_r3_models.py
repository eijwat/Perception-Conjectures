"""第3回: 上位の図を軽い標準の模型で点検。図は説明文と実際の画像の寸法から作り直した(元の画像は使わない/写さない)。
縁の位置 = ぼかした後の輝度の傾きが最大の点。ぼけの幅は網膜の光学(約1分)より大きい、初期の受容野の幅まで動かす。"""
import numpy as np, sqlite3, os
from scipy.ndimage import gaussian_filter as G, map_coordinates as mc
from PIL import Image
R=8 # 超解像
def tr(z,mode): return {'線形':z,'平方根':z**.5,'対数':np.log(z+.02)}[mode]
def edge(z,x0,y0,nx,ny,rng,s,sign):
    t=np.arange(-rng,rng,.25); v=mc(z,[y0+t*ny,x0+t*nx],order=1); g=np.gradient(v)*sign; k=np.argmax(g)
    if 0<k<len(g)-1: a,b,c=g[k-1:k+2]; return t[k]+.25*.5*(a-c)/(a-2*b+c)
    return t[k]
# 1 佐々木の彎曲錯視: ひし形の半対角16px(元画像の寸法)、円は内接
def sasaki(bg,disc,s,mode,off=0.,d=16.):
    n=int(60*R); c=n/2; y,x=np.mgrid[:n,:n]-c+.5; z=np.full((n,n),bg); z[(abs(x)+abs(y))<d*R]=1.; z[(x*x+y*y)<((d/2**.5-off)*R)**2]=disc
    z=G(tr(z,mode),s*R); nx=ny=2**-.5; L=d*R/2**.5; o=[]
    for f in(0,.15,.3,.45,.6): # 辺の中点からの割合。外向きが正
        tx,ty=-ny*f*L,nx*f*L; o.append(edge(z,c-.5+nx*L+tx,c-.5+ny*L+ty,nx,ny,4*R,s,-1 )/R)
    return o
lin=lambda v:((v/255+.055)/1.055)**2.4 if v>10 else 0.
print('1 佐々木: 外側の縁のずれ(px, +外) 辺の中点→端 / 中点寄り(0.15)−端寄り(0.6)が正なら中央が外へふくらむ')
for lab,bg,di in(('左: 灰地・白・黒円(報告 外へ)',lin(204),0.),('右: 黒地・白・灰円(報告 内へ)',0.,lin(153))):
    for mode in('線形','平方根','対数'):
        for s in(.7,1.5): o=sasaki(bg,di,s,mode); print(' ',lab,mode,f'ぼけ{s}px',np.round(o,2),'曲がり',round(o[1]-o[4],2))
# 2 ブルドン: 頂点で向き合う細い三角形2つ、左上の辺が一直線
def bourdon(pol,s,mode,half=8.,L=40.):
    n=int(120*R); c=n/2; y,x=np.mgrid[:n,:n]-c+.5; h=abs(x)*np.tan(np.radians(half)); m=(y>0)&(y<h)&(abs(x)<L*R); z=m.astype(float) if pol=='白' else 1-m.astype(float)
    z=G(tr(z,mode),s*R); return [edge(z,c-.5+u*R,c-.5,0,1,5*R,s,1 if pol=='白' else -1)/R for u in(2,4,8,16,30)]
print('2 ブルドン: 一直線の辺のずれ(px, 負=図の外=凸の側) 接点から2,4,8,16,30px')
for pol in('黒','白'):
    for mode in('線形','平方根','対数'): o=bourdon(pol,1.5,mode); print('  図は',pol,mode,np.round(o,2),'接点側−端',round(o[0]-o[-1],2))
