"""AGE01: 刺激と弱らせ方"""
import sys,os; sys.path.insert(0,'analysis/same')
from fv import *
from scipy.ndimage import gaussian_filter
F=30; CUT=10; KG=24                 # コマ数(20ミリ秒ずつ)、答えを平均しはじめるコマ、縞の数
def grat(phase,c,n=382,ri=55/2,ro=191):
    y,x=np.mgrid[:n,:n]-(n-1)/2;r=np.hypot(x,y);th=np.arctan2(y,x); im=.5+.5*c*np.sin(KG*(th-np.radians(phase)));im[(r>ro)|(r<ri)]=1.;return im
def tex(s,rng):
    z=gaussian_filter(rng.normal(size=(600,600)),s,mode='wrap');z=(z-z.mean())/z.std();return 1/(1+np.exp(-2*z))
SP=1.5                              # 1コマの回転(度)。縞1周期15度の1/10
SLOW=[.3,.1,.03,.01,.003]; CON=[.3,.1,.03,.01]
def build():
    """名前つきの動画。返り値 names, X(件数,コマ,1,受け手), 流れの向き(模様だけ)"""
    p='data/analysis/age01/stim.npz'
    if os.path.exists(p): d=np.load(p); return list(d['names']),torch.tensor(d['X']),d['tdir']
    N=[];X=[];one=lambda im:render([im])[:,0,0].expand(F,-1); add=lambda n,m:(N.append(n),X.append(m))
    for C in(48,207):
        for l,t in(([0,C,255],'o'),([255,C,0],'m')): add(f'ring{C}{t}',one(ring(l,24)))
    for l,t in(([0,207,255],'o'),([255,207,0],'m')):
        for s in(1,-1): add(f'rot{t}{"+" if s>0 else "-"}',render([ring(l,24,phase=s*SP*f) for f in range(F)])[:,0,0])
    for ph in(0,3.75,7.5,11.25):
        for s in(1,-1):
            g=lambda v,c:render([grat(ph+s*v*(f-F/2),c) for f in range(F)])[:,0,0]; k=f'{ph}{"+" if s>0 else "-"}'
            add('g_full_'+k,g(SP,1.)); [add(f'g_slow{v}_'+k,g(SP*v,1.)) for v in SLOW]; [add(f'g_con{c}_'+k,g(SP,c)) for c in CON]
    rng=np.random.default_rng(20261226); D=[]
    for k in range(8):
        t=tex([8,14,24][k%3],rng);a=2*np.pi*k/8; D.append((np.sin(a),np.cos(a))); add(f'move{k}',render([np.roll(t,(round(np.sin(a)*4*f),round(np.cos(a)*4*f)),(0,1))[:382,:382] for f in range(F)])[:,0,0])
    X=torch.stack(X)[:,:,None]; np.savez(p,names=N,X=X.numpy(),tdir=np.array(D)); return N,X,np.array(D)
