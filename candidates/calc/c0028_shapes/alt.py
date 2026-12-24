import os,sys
for v in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
sys.dont_write_bytecode=True; sys.path.insert(0,'/home/deephp/Claude/Perception-Conjectures')
import numpy as np, json
from tools.models import occlusion_scenes as O
N=O.SIZE
def cover(rng,k,kind):
    m=np.zeros((k,N,N),bool)
    if kind=='strip': return O.strips(rng,k)
    if kind=='wide': return O.strips(rng,k,widths=(7,10))
    if kind=='square':                       # compact squares 5-10 px, expected coverage 10%
        wid=np.arange(5,11); hits=(wid+N-1)**2; p=hits/hits.sum(); share=(p*wid**2/hits).sum()
        for i,c in enumerate(rng.poisson(-np.log(.9)/share,k)):
            for w in rng.choice(wid,c,p=p):
                a,b=rng.integers(1-w,N,2); m[i,max(a,0):a+w,max(b,0):b+w]=True
        return m
    if kind=='half':                         # one straight shadow border anywhere, any direction
        y,x=np.mgrid[:N,:N]-9.5; th=rng.uniform(0,2*np.pi,k); d=rng.uniform(-13,13,k)
        return np.cos(th)[:,None,None]*x+np.sin(th)[:,None,None]*y>d[:,None,None]
def scenes(seed,count):
    r=np.random.default_rng(seed); k=int(count*.2)
    s=dict(R1=O.dead_leaves(r,count),I1=O.light(r,count),I2=O.light(r,k),R2=O.dead_leaves(r,k)); return s,k
def data(s,k,kind,seed):
    R,L=s['R1'],s['I1'].copy(); r=np.random.default_rng(seed)
    if kind in('strip','wide','square','half'):
        M=cover(r,k,kind); L[:k]=np.where(M,s['I2'],L[:k])
    X=R*L
    if kind.startswith('noise'): X=X+r.normal(0,float(kind[5:]),X.shape)
    return X.reshape(len(X),-1).astype('f4'),R[:,O.C,O.C]
def main(seed):
    s,k=scenes(7_000_000+seed,20000); t,kt=scenes(8_000_000+seed,4000); out=[]
    for kind in('none','strip','wide','square','half','noise0.03','noise0.06'):
        X,Y=data(s,k,kind,9_000_000+seed); Xt,Yt=data(t,kt,kind,9_500_000+seed)
        for h in(4,32):
            net=O.Net(h,3_500_000+seed).train(X,Y)
            d=dict(seed=seed,kind=kind,h=h,r2=float(1-np.mean((net.predict(Xt)-Yt)**2)/Yt.var()))
            for w in(2,3,4):
                for q in(2,4,6): d[f'w{w}{q}']=O.illusion(net,O.white_pair(w,q))
                d[f'c{w}']=O.illusion(net,O.checker_pair(w))
            for z in(2,4,6): d[f's{z}']=O.illusion(net,O.contrast_pair(z))
            out.append(d)
    json.dump(out,open(f'{os.path.dirname(os.path.abspath(__file__))}/out/{seed}.json','w'))
main(int(sys.argv[1]))
