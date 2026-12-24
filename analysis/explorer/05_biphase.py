"""局所の輝度波形の位相(双位相): 線に沿った L* の3次モーメント S=<x^3>/s^3(明るい細線:+, 暗い細線:-) と A=<H(x)^3>/s^3(のこぎり波)。
 さらに A>0 に向きをそろえて、色(a*,b*)の波が明るさの波の前(+)か後(-)かを交差スペクトルで測る。引数: shard nshard"""
import importlib
from common import *
f2=importlib.import_module('02_features'); from scipy import ndimage as nd
from scipy.signal import hilbert
X,S,m=f2.X,f2.S,f2.m
def tiles(L,a,b,T,rng,nt=24,scr=False):
    H,W=L.shape
    gx,gy=f2.gr(L,1.0); out=[]
    c=[(y,x) for y in range(T//2,H-T//2+1,max(T//2,1)) for x in range(T//2,W-T//2+1,max(T//2,1))]
    if len(c)>nt: c=[c[k] for k in rng.permutation(len(c))[:nt]]
    t=np.arange(-T//2,T//2); off=np.linspace(-T/4,T/4,9); w=np.hanning(T)
    for y,x in c:
        A,B=gx[y-T//2:y+T//2,x-T//2:x+T//2],gy[y-T//2:y+T//2,x-T//2:x+T//2]; e=(A*A+B*B).mean()
        if e<.3: continue
        th=.5*np.arctan2(2*(A*B).mean(),(A*A-B*B).mean()); co=np.hypot(2*(A*B).mean(),(A*A-B*B).mean())/e
        cs,sn=np.cos(th),np.sin(th); py=y+t[None]*sn+off[:,None]*cs; px=x+t[None]*cs-off[:,None]*sn
        P=[nd.map_coordinates(u,[py,px],order=1,mode='reflect') for u in(L,a,b)]
        P=[(p-p.mean(1,keepdims=True))*w for p in P]; P=[p-p.mean(1,keepdims=True) for p in P]
        l=P[0]; sd=np.sqrt((l*l).mean()); 
        if sd<2: continue
        hl=np.imag(hilbert(l,axis=1)); s3=(l**3).mean()/sd**3; a3=(hl**3).mean()/sd**3; sg=np.sign(a3) or 1
        F=[np.fft.rfft(p,axis=1)[:,1:] for p in P]; z=[]
        for k in(1,2):
            den=np.sqrt((abs(F[0])**2).sum()*(abs(F[k])**2).sum()); q=(F[0]*np.conj(F[k])).sum()/(den+1e-9) if (abs(P[k])**2).mean()>9 else np.nan
            z.append(complex(q) if np.isnan(q) else (q.real+1j*sg*q.imag))
        out.append((e**.5,co,s3,abs(a3),z[0].real,z[0].imag,z[1].real,z[1].imag))
    return np.array(out)
def job(i):
    H,W=S[i]; o=dict(i=i)
    if min(H,W)<150: return o
    rng=np.random.RandomState(i); _,L,a,b=[z.astype(np.float32) for z in f2.lab(np.array(X[i,:H,:W]))]; y0,y1,x0,x1,_=f2.trim(L,a,b); L,a,b=[z[y0:y1,x0:x1] for z in(L,a,b)]
    for T in(48,128):
        if min(L.shape)<T: continue
        q=tiles(L,a,b,T,rng)
        if len(q)<4: continue
        w=q[:,0]*q[:,1]; w/=w.sum(); o[f'n{T}']=len(q); o[f'coh{T}']=q[:,1].mean(); o[f'S{T}']=(w*q[:,2]).sum(); o[f'A{T}']=(w*q[:,3]).sum(); o[f'aS{T}']=(w*abs(q[:,2])).sum()
        for k,nm in((4,'a'),(6,'b')):
            g=np.isfinite(q[:,k]); 
            if g.sum()>=4 and w[g].sum()>.2: v=w[g]/w[g].sum(); o[f'{nm}in{T}']=(v*q[g,k]).sum(); o[f'{nm}qu{T}']=(v*q[g,k+1]).sum()
    # 位相かき混ぜの対照(明るさのみ)
    q=tiles(f2.scr(L,rng),a*0,b*0,48,rng,nt=12)
    if len(q)>=4: w=q[:,0]*q[:,1]; w/=w.sum(); o['A48_scr']=(w*q[:,3]).sum(); o['aS48_scr']=(w*abs(q[:,2])).sum()
    return o
if __name__=='__main__':
    import sys; os.nice(10); from multiprocessing import Pool
    sh,ns=int(sys.argv[1]),int(sys.argv[2])
    with Pool(int(sys.argv[3]) if len(sys.argv)>3 else 4) as P: R=P.map(job,[k for k in range(sh,len(m),ns) if m.grp[k]!='trick' and m.frames[k]<=1],chunksize=20)
    pd.DataFrame(R).to_csv(OUT+f'biph_{sh:02d}.csv',index=False); print(sh,len(R))
