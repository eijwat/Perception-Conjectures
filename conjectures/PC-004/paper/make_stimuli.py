"""図1・図2と、雲状模様の動画の見本を作る。使い方: python make_stimuli.py (numpy scipy matplotlib pillow が要る)
模様は code/stim.py と同じ種・同じ順で作るので、実験に使った物と同じ。data/lattice.npy は格子点の位置(行、列。画素)、data/cloud_input.npz は網に入れた明るさ。"""
import csv,os
import numpy as np
from scipy.stats import rankdata
from scipy.ndimage import gaussian_filter,map_coordinates
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation,PillowWriter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
plt.rcParams.update({'font.family':'Noto Sans CJK JP','font.size':11,'text.color':'#191919','axes.labelcolor':'#444444','xtick.color':'#666666','ytick.color':'#666666','axes.edgecolor':'#cccccc','axes.spines.top':False,'axes.spines.right':False})
B,O='#257de0','#f47230'
# ---- 静止図形
def disk(lv,n=600):
    y,x=np.mgrid[:3*n,:3*n]-(3*n-1)/2;r=np.hypot(x,y)/(1.5*n);t=np.degrees(np.arctan2(y,x))%360;im=np.array(lv,float)[(t/(360/len(lv))).astype(int)%len(lv)];im[(r>1)|(r<27.5/191)]=255;return im.reshape(n,3,n,3).mean((1,3))
L=[0,64,255,192];fig,ax=plt.subplots(1,3,figsize=(12,4.5),layout='constrained')
for A,lv,t in zip(ax,(L*12,L[::-1]*12,(L+L[::-1])*6),('蛇の並び','鏡映','静止対照')): A.imshow(disk(lv),cmap='gray',vmin=0,vmax=255);A.set_title(t,fontsize=16);A.axis('off')
fig.savefig('figures/fig1_static.png',dpi=130);plt.close(fig)
# ---- 雲状模様の動き
N,T=382,32;g=np.random.default_rng(20261229)
def tex(s): z=gaussian_filter(g.normal(size=(700,700)),s,mode='wrap');z=(z-z.mean())/z.std();return 1/(1+np.exp(-2*z))
Y,X=np.mgrid[:N,:N].astype(float);TX={s:[tex(s) for _ in range(6)] for s in (6,14,28)};A6=np.radians(np.arange(6)*60+10);m0=(N-1)/2
samp=lambda t,y,x:map_coordinates(t,[y,x],order=1,mode='grid-wrap')
tr=lambda s,v,k:np.stack([samp(TX[s][k],Y-v*f*np.sin(A6[k]),X-v*f*np.cos(A6[k])) for f in range(T)])
def spin(k,s=1,w=4/150): return np.stack([samp(TX[14][k],m0+np.cos(-s*w*f)*(Y-m0)+np.sin(-s*w*f)*(X-m0),m0-np.sin(-s*w*f)*(Y-m0)+np.cos(-s*w*f)*(X-m0)) for f in range(T)])
def grow(k,s=1,w=4/150): return np.stack([samp(TX[14][k],m0+np.exp(-s*w*(f-T/2))*(Y-m0),m0+np.exp(-s*w*(f-T/2))*(X-m0)) for f in range(T)])
c=np.load('data/lattice.npy');
Z=np.load('data/cloud_input.npz')   # 実験で網に入れた値そのもの
M=tr(14,2,0);H=Z['speed2'];u=np.array([np.cos(A6[0]),np.sin(A6[0])]);p0=np.array([130.,175.])
kw=dict(cmap='gray',vmin=0,vmax=1);F=(0,10,20,31)
def track(A,f,hexa=False):
    q=p0+2*f*u;o=m0 if hexa else 0
    A.plot(*(p0-o),'o',ms=5,mfc='none',mec=B,mew=1.3);
    if f: A.annotate('',xy=q-o,xytext=p0-o,arrowprops=dict(arrowstyle='-|>',color=B,lw=2.2,shrinkA=3,shrinkB=0))
def hexp(A,v,ms): h=A.scatter(c[:,1],c[:,0],c=v,s=ms,marker='h',linewidths=0,**kw);A.set_xlim(-200,200);A.set_ylim(200,-200);A.set_aspect('equal');A.axis('off');return h
fig=plt.figure(figsize=(12,11.2),layout='constrained');sf=fig.subfigures(2,1,height_ratios=[2.05,1.05]);ax=sf[0].subplots(2,4)
for j,f in enumerate(F):
    ax[0,j].imshow(M[f],**kw);ax[0,j].axis('off');ax[0,j].set_title(f'{f*20} ms',fontsize=13);track(ax[0,j],f);hexp(ax[1,j],H[f],38);track(ax[1,j],f,True)
ax[0,0].text(-.06,.5,'動画',transform=ax[0,0].transAxes,rotation=90,va='center',ha='right',fontsize=13);ax[1,0].text(-.06,.5,'網に入る明るさ(721格子点)',transform=ax[1,0].transAxes,rotation=90,va='center',ha='right',fontsize=13)
sf[0].suptitle('A  速さ2の雲の動き(1コマに2画素)。青い矢印は、はじめからの移動',x=.01,ha='left',fontsize=14)
bx=sf[1].subplots(1,6);b=tr(14,4,0);V=[('細かい模様',tr(6,4,0)[0],'t'),('粗い模様',tr(28,4,0)[0],'t'),('低コントラスト(0.1)',.5+.1*(b[0]-.5),'t'),('雑音の中',None,'t'),('回転',spin(1)[0],'r'),('拡大',grow(1)[16],'e')]
for A,(n,im,k) in zip(bx,V):
    if im is None: hexp(A,Z['noise'],13)
    else: A.imshow(im,**kw);A.axis('off')
    A.set_title(n,fontsize=12);o=0 if im is not None else -m0;ar=dict(arrowstyle='-|>',color=B,lw=2.2)
    if k=='t': A.annotate('',xy=np.array([m0,m0])+55*u+o,xytext=np.array([m0,m0])-55*u+o,arrowprops=ar)
    if k=='r':
        for s in (0,180): A.annotate('',xy=(m0+110*np.cos(np.radians(s+50)),m0+110*np.sin(np.radians(s+50))),xytext=(m0+110*np.cos(np.radians(s-50)),m0+110*np.sin(np.radians(s-50))),arrowprops=dict(ar,connectionstyle='arc3,rad=-.45'))
    if k=='e':
        for s in (45,135,225,315): v=np.array([np.cos(np.radians(s)),np.sin(np.radians(s))]);A.annotate('',xy=m0+140*v,xytext=m0+50*v,arrowprops=ar)
sf[1].suptitle('B  ほかの動画の例(矢印は雲の動きの向き)',x=.01,ha='left',fontsize=14);fig.savefig('figures/fig2_clouds.png',dpi=130);plt.close(fig)
fig,ax=plt.subplots(1,2,figsize=(8,4.4),layout='constrained');i0=ax[0].imshow(M[0],**kw);ax[0].axis('off');ax[0].set_title('動画(速さ2)');h0=hexp(ax[1],H[0],24);ax[1].set_title('網に入る明るさ');fig.suptitle('5倍ゆっくり',fontsize=10,color='#666666')
FuncAnimation(fig,lambda f:(i0.set_data(M[f]),h0.set_array(H[f])),frames=T).save('figures/movie1_speed2.gif',writer=PillowWriter(fps=10),dpi=80);plt.close(fig)
W=[('遅い(速さ1)',tr(14,1,0)),('速さ4',b),('速い(速さ8)',tr(14,8,0)),('細かい模様',tr(6,4,0)),('粗い模様',tr(28,4,0)),('低コントラスト(0.1)',.5+.1*(b-.5)),('回転',spin(1)),('拡大',grow(1))]
fig,ax=plt.subplots(2,4,figsize=(10,5.6),layout='constrained');I=[]
for A,(n,m) in zip(ax.flat,W): I.append(A.imshow(m[0],**kw));A.set_title(n);A.axis('off')
fig.suptitle('5倍ゆっくり',fontsize=10,color='#666666');FuncAnimation(fig,lambda f:[i.set_data(m[f]) for i,(n,m) in zip(I,W)],frames=T).save('figures/movie2_conditions.gif',writer=PillowWriter(fps=10),dpi=70);plt.close(fig)
