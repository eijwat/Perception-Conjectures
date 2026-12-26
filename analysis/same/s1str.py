"""錯視の「強さ」と課題の誤差。50個。"""
import numpy as np,h5py
def rd(p):
    with h5py.File(p) as f: return np.array(f[list(f.keys())[0]]).ravel()
L=np.array([rd(f'data/models/flyvis/results/flow/0000/{i:03d}/validation/loss.h5').min() for i in range(50)])
D=[np.load(f'data/analysis/same1/n{i:03d}.npz') for i in range(50)];nm=list(D[0]['names']);F=np.stack([d['flow'] for d in D]).astype(float);F-=F[:,:1]
dy,dx=np.load('data/analysis/same1/rc.npy').T;r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
T=((F[:,:,0]*(-dy/np.maximum(r,1))-F[:,:,1]*(dx/np.maximum(r,1)))[:,:,m]).mean(-1);Cs=[16,48,80,128,175,207,239]
A=np.stack([(T[:,nm.index(f'ring{c}o')]-T[:,nm.index(f'ring{c}m')])/2 for c in Cs],1)
rms=np.sqrt((F**2).sum(2).mean(-1));g=lambda p:[i for i,x in enumerate(nm) if x.startswith(p)]
sw=(A[:,4:6].mean(1)-A[:,1:3].mean(1))   # 明るい灰−暗い灰: 向きの決まった強さ
ring,mv,st=(rms[:,g(p)].mean(1) for p in('ring','move','still'))
R=lambda x:np.argsort(np.argsort(x));rng=np.random.default_rng(1)
def sp(x,lab,k=slice(None)):
    a,b=R(-L[k]),R(x[k]);c=np.corrcoef(a,b)[0,1];p=np.mean([abs(np.corrcoef(rng.permutation(a),b)[0,1])>=abs(c) for _ in range(4000)]);bins=[np.median(x[q]).round(4) for q in np.split(np.argsort(L),5)] if isinstance(k,slice) else ''
    print(lab,'成績のよさとの順位相関',c.round(2),'p',p.round(4),bins)
sp(sw,'共通の向きの錯視の強さ');sp(np.abs(A).mean(1),'向きを問わない強さ |A|');sp(sw/ring,'円盤への答え全体で割る');sp(sw/mv,'動く模様への答えで割る')
sp(ring,'円盤への答えの大きさ');sp(st,'止まった模様への答えの大きさ');sp(mv,'動く模様への答えの大きさ')
sp(sw,'最下位10個を除く 錯視の強さ',np.argsort(L)[:40]);sp(sw,'最下位1個を除く',np.argsort(L)[:49])
