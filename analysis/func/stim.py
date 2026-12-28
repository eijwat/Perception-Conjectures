"""いろいろな動き。1条件6本、32コマ(1コマ20ms)。out: stim.npz X(条件,6,コマ,721) U,V(正しい動き、画素/コマ、下向きが正)"""
import sys;sys.path.insert(0,'analysis/same')
from fv import *
from scipy.ndimage import gaussian_filter,map_coordinates
from concurrent.futures import ThreadPoolExecutor
N=382;T=32;g=np.random.default_rng(20261229);c=rc();cy,cx=c[:,0],c[:,1]
def tex(s):
    z=gaussian_filter(g.normal(size=(700,700)),s,mode='wrap');z=(z-z.mean())/z.std();return 1/(1+np.exp(-2*z))
Y,Xx=np.mgrid[:N,:N].astype(float);TX={s:[tex(s) for _ in range(6)] for s in (6,14,28)};A=np.radians(np.arange(6)*60+10)
def samp(t,y,x): return map_coordinates(t,[y,x],order=1,mode='grid-wrap')
def tr(s,v,k,pos=None):
    pos=np.arange(T)*v if pos is None else pos
    return np.stack([samp(TX[s][k],Y-p*np.sin(A[k]),Xx-p*np.cos(A[k])) for p in pos])
def con(m,q): return .5+q*(m-.5)
o=np.ones(721);C={}
def lin(v): return [(v*np.cos(a)*o,v*np.sin(a)*o) for a in A]
def add(n,ms,uv): C[n]=(ms,uv)
for v in (.25,.5,1,2,4,8,16): add(f'speed{v}',[tr(14,v,k) for k in range(6)],lin(v))
b=[tr(14,4,k) for k in range(6)]
for q in (.05,.1,.2,.4): add(f'con{q}',[con(m,q) for m in b],lin(4))
for q in (.1,.3): add(f'lum{q}',[m*q for m in b],lin(4))
for s in (6,28): add(f'scale{s}',[tr(s,4,k) for k in range(6)],lin(4))
add('slowfaint',[con(tr(14,1,k),.2) for k in range(6)],lin(1))
m0=(N-1)/2;rot=[];ex=[];ru=[];eu=[];w=4/150
for k in range(6):
    s=1 if k%2 else -1;r=[];e=[]
    for f in range(T):
        a=-s*w*f;r.append(samp(TX[14][k],m0+np.cos(a)*(Y-m0)+np.sin(a)*(Xx-m0),m0-np.sin(a)*(Y-m0)+np.cos(a)*(Xx-m0)))
        z=np.exp(-s*w*(f-T/2));e.append(samp(TX[14][k],m0+z*(Y-m0),m0+z*(Xx-m0)))
    rot.append(np.stack(r));ex.append(np.stack(e));ru.append((-s*w*cy,s*w*cx));eu.append((s*w*cx,s*w*cy))
add('rotate',rot,ru);add('expand',ex,eu)
P=np.hypot(Y-m0,Xx-m0)<80;pm=np.hypot(cy,cx)<70
add('patch',[np.where(P,m,TX[14][(k+1)%6][:N,:N]) for k,m in enumerate(b)],[(np.where(pm,u,np.nan),np.where(pm,v,np.nan)) for u,v in lin(4)])
for n,s in (('onedge',1),('offedge',-1)):
    E=[np.stack([.5+s*.5*(1/(1+np.exp(np.clip(((Xx-m0)*np.cos(a)+(Y-m0)*np.sin(a)-(-200+12.5*f))/4,-50,50)))-.5) for f in range(T)]) for a in A];add(n,E,lin(12.5))
sg=(-1.)**(np.arange(T)//2);add('revphi',[.5+(m-.5)*sg[:,None,None] for m in b],lin(4))
add('turn',[tr(14,4,k,np.where(np.arange(T)<20,np.arange(T),40-np.arange(T))*4.) for k in range(6)],[(-u,-v) for u,v in lin(4)])
fl=np.sin(2*np.pi*5*np.arange(T)*.02);add('flicker',[.5+(TX[14][k][:N,:N]-.5)*fl[:,None,None] for k in range(6)],lin(0))
add('still',[np.repeat(TX[14][k][None,:N,:N],T,0) for k in range(6)],lin(0))
names=list(C)
def R(x): return EYE(torch.tensor(np.asarray(x),dtype=torch.float32)[:,None]).reshape(T,-1).numpy()
torch.set_num_threads(6);X=np.stack([np.stack([R(m) for m in C[n][0]]) for n in names])
for q in (.1,.3): X=np.concatenate([X,X[names.index('speed4')][None]+q*g.normal(size=X.shape[1:])]);names.append(f'noise{q}');C[f'noise{q}']=(None,lin(4))
U=np.array([[u for u,v in C[n][1]] for n in names]);V=np.array([[v for u,v in C[n][1]] for n in names])
np.savez('data/analysis/func/stim.npz',X=X.astype('f4'),U=U,V=V,names=names);print(X.shape,X.min(),X.max(),names)
