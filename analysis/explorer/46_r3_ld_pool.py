"""周辺視の要約統計の模型(自作の小さな版)。Portilla & Simoncelli 型の統計を、重なるガウス窓の中で合わせ、雑音から絵を作り直す。
簡略化: (1)窓の大きさはどこでも同じ(離心度で変えない) (2)可逆ピラミッドでなく対数ガボール4方位x3細かさ(波長4,8,16px) (3)画素の自己相関は±3pxと、ぼかした絵の±9px
(4)振幅の相関は同じ細かさの方位間、隣の細かさの全方位、8近傍の半分 (5)細かさをまたぐ位相は同じ方位のみ (6)端は輪につなぎ、両端をなだらかに地の明るさへ (7)白黒のみ"""
import os; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import sys,time,importlib,numpy as np; from scipy.optimize import minimize; from scipy import fft as sf; from multiprocessing import Pool
K=importlib.import_module('45_r3_ld_mark'); N=128
fy=np.fft.fftfreq(N)[:,None]; fx=np.fft.fftfreq(N)[None]; R=np.hypot(fy,fx); R[0,0]=1; TH=np.arctan2(fy,fx)
H=[]
for lam in(4.,8.,16.):
    for o in range(4):
        d=np.angle(np.exp(1j*(TH-o*np.pi/4))); h=np.exp(-np.log(R*lam)**2/(2*np.log(.6)**2))*np.exp(-d**2/(2*.4**2)); h[0,0]=0; H.append(2*h)
H=np.array(H); LP=np.exp(-2*np.pi**2*4*(np.where(R==1,0,R))**2); LP[0,0]=1
OF=[(a,b) for a in range(0,4) for b in range(-3,4) if a>0 or b>0]
MO=[(0,1),(1,0),(1,1),(1,-1)]
PA=[(s*4+i,s*4+j) for s in range(3) for i in range(4) for j in range(i,4)]+[(s*4+i,(s+1)*4+j) for s in range(2) for i in range(4) for j in range(4)]
E0=1e-3
def fwd(x,r=None):
    """統計の地図 q。r(同じ形の感度)があれば x の勾配を返す"""
    X=sf.fft2(x); c=sf.ifft2(X[None]*H); m=np.sqrt(abs(c)**2+E0**2); l=sf.ifft2(X*LP).real; q=[x,x**2,x**3,x**4]
    for z,k in((x,1),(l,3)): q+=[z*np.roll(z,(-a*k,-b*k),(0,1)) for a,b in OF]
    q+=list(m); q+=[m[i]*m[j] for i,j in PA]
    for k in range(12): q+=[m[k]*np.roll(m[k],(-a*2**(k//4+1),-b*2**(k//4+1)),(0,1)) for a,b in MO]
    ph=[c[k]*np.conj(c[k+4])**2/(m[k+4]) for k in range(8)] # 細かい帯 x (粗い帯の位相を2倍)の共役
    ph=[c[k]*np.conj(c[k+4]**2)/m[k+4] for k in range(8)]
    for z in ph: q+=[z.real,z.imag]
    q=np.array(q)
    if r is None: return q
    n=0; gx=r[0]+2*x*r[1]+3*x**2*r[2]+4*x**3*r[3]; n=4; gl=0
    for z,k in((x,1),(l,3)):
        g=np.zeros_like(x)
        for a,b in OF: g+=r[n]*np.roll(z,(-a*k,-b*k),(0,1))+np.roll(r[n]*z,(a*k,b*k),(0,1)); n+=1
        if k==1: gx=gx+g
        else: gl=g
    gm=r[n:n+12].copy(); n+=12
    for i,j in PA: gm[i]+=r[n]*m[j]; gm[j]+=r[n]*m[i]; n+=1
    for k in range(12):
        for a,b in MO: S=(a*2**(k//4+1),b*2**(k//4+1)); gm[k]+=r[n]*np.roll(m[k],(-S[0],-S[1]),(0,1))+np.roll(r[n]*m[k],S,(0,1)); n+=1
    gc=np.zeros_like(c) # dL = Re(conj(gc) dc)
    for k in range(8):
        w=r[n]+1j*r[n+1]; n+=2; u=c[k+4]; M=m[k+4]
        gc[k]+=w*u**2/M; gc[k+4]+=2*np.conj(w)*c[k]*np.conj(u)/M; gm[k+4]+=-(np.conj(w)*c[k]*np.conj(u**2)).real/M**2
    gc+=gm*c/m
    return gx+sf.ifft2(sf.fft2(gl)*LP).real+sf.ifft2((sf.fft2(gc)*H).sum(0)).real
def win(D,off):
    s=D/2.355; c=np.arange(-s+off%s,N+s,s); W=np.exp(-.5*((np.arange(N)[None]-c[:,None])/s)**2); W=W[W.sum(1)>.3*W.sum(1).max()]; return W/W.sum(1,keepdims=True)
def taper(z):
    t=np.clip(np.minimum(np.arange(N),np.arange(N)[::-1])/12.,0,1); t=.5-.5*np.cos(np.pi*t); mu=z[:,:50].mean(); return (z-mu)*t[:,None]*t[None]
def synth(z,D,seed,it=150):
    g=np.random.RandomState(seed); x0=taper(z); sd=x0.std(); x0=x0/sd; Wy,Wx=win(D,g.uniform(0,D)),win(D,g.uniform(0,D)); q=fwd(x0); sc=q.reshape(len(q),-1).std(1)+1e-3; T=Wy@q@Wx.T; n=T.size
    def f(v):
        x=v.reshape(N,N); r=(Wy@fwd(x)@Wx.T-T)/sc[:,None,None]; return .5*(r**2).sum()/n*1e3, fwd(x,(Wy.T@(r/sc[:,None,None])@Wx)/n*1e3).ravel()
    v0=g.normal(0,.5,N*N); L0=f(v0)[0]; o=minimize(f,v0,jac=True,method='L-BFGS-B',options=dict(maxiter=it,maxcor=12)); return o.x.reshape(N,N),o.fun/L0,f
def noband(z,f): # 帯のない地: 左の地を縞にそって延ばす
    from scipy.ndimage import map_coordinates as mc
    y,x=np.mgrid[:N,:N]; per=1/f[1]; k=np.ceil(np.maximum(x-44,0)/per); return mc(z,[y,x-k*per],order=1)
def cases():
    o=[]
    for nm,fn,two in K.FR:
        z=K.load(fn); o.append((nm,z,two))
        if fn in('g01-01','g03-08','g04-08'): o.append((nm.split('・')[0]+'・帯なし(対照)',noband(z,K.freq(z)),-1))
    return o
def job(a):
    i,D,seed=a; nm,z,two=cases()[i]; f=K.freq(z); base=cases()[i-1][1] if two==-1 else z; tz=taper(base); ref=K.prof(tz/tz.std(),K.freq(base)); ref=ref[1][abs(ref[0])<15].max(); x,l,_=synth(z,D,seed); return i,D,seed,K.count(x,f,10,ref)[0],l,K.oldidx(x,f),x.astype('f4')
if __name__=='__main__':
    if sys.argv[1:]==['test']:
        z=cases()[0][1]; x,l,f=synth(z,32,0,3); g=np.random.RandomState(1); v=g.normal(size=N*N); d=g.normal(size=N*N); e=1e-5; print('勾配の検算',(f(v+e*d)[0]-f(v-e*d)[0])/2/e, f(v)[1]@d); t=time.time(); [f(v) for _ in range(5)]; print('1回',(time.time()-t)/5,'秒')
    else:
        ns=int(sys.argv[1]); J=[(i,D,s) for D in(20,32,50) for s in range(ns) for i in range(8)]; t=time.time()
        with Pool(4) as p: r=p.map(job,J,chunksize=1)
        np.savez_compressed(K.D+'ld_synth.npz',meta=np.array([q[:6] for q in r],float),x=np.array([q[6] for q in r])); C=cases(); print('秒',round(time.time()-t))
        for D in(20,32,50):
            print('窓の直径',2*D,'px(元の画素)')
            for i,(nm,_,two) in enumerate(C):
                q=[a for a in r if a[0]==i and a[1]==D]; n=np.array([a[3] for a in q]); print('  ',nm,'報告',{1:'二本',0:'一本',-1:'-'}[two],'| 二本',(n>=3).sum(),'一本',(n==2).sum(),'見えない',(n<2).sum(),'/',len(n),'| 残りの誤差',round(np.median([a[4] for a in q]),5),'前の指標',round(np.median([a[5] for a in q]),2))
