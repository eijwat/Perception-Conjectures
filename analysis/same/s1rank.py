import numpy as np,glob,h5py,os
R='data/models/flyvis/results/flow/0000/'
def rd(p):
    with h5py.File(p) as f: return np.array(f[list(f.keys())[0]]).ravel()
L=[]
for i in range(50):
    c=[p for p in glob.glob(f'{R}{i:03d}/validation*/**/*',recursive=True) if os.path.isfile(p) and 'loss' in p or p.endswith('epe.h5')]
    if i==0: print(c)
    L.append(min(rd(p).min() for p in c[:1]) if c else np.nan)
L=np.array(L);print('誤差',L.round(3));print('番号との順位相関',np.corrcoef(np.argsort(np.argsort(L)),np.arange(50))[0,1].round(3))
D=[np.load(f'data/analysis/same1/n{i:03d}.npz') for i in range(50)];nm=list(D[0]['names']);F=np.stack([d['flow'] for d in D]).astype(float);F-=F[:,:1]
dy,dx=np.load('data/analysis/same1/rc.npy').T;r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
T=((F[:,:,0]*(-dy/np.maximum(r,1))-F[:,:,1]*(dx/np.maximum(r,1)))[:,:,m]).mean(-1)
Cs=[16,48,80,128,175,207,239];A=np.stack([(T[:,nm.index(f'ring{c}o')]-T[:,nm.index(f'ring{c}m')])/2 for c in Cs],1)
def nz(x): x=x-x.mean(-1,keepdims=True);return x/np.linalg.norm(x,axis=-1,keepdims=True)
rk=np.argsort(np.argsort(L));rng=np.random.default_rng(0)
def test(P,lab):
    n=50;S=P.copy();np.fill_diagonal(S,np.nan);each=np.nanmean(S,1);r0=np.corrcoef(rk,np.argsort(np.argsort(each)))[0,1]
    b=[np.nanmean(S[np.ix_(k,k)]) for k in np.split(np.argsort(L),5)]
    d=b[0]-b[-1];nul=[]
    for _ in range(5000):
        o=rng.permutation(50);nul.append(np.nanmean(S[np.ix_(o[:10],o[:10])])-np.nanmean(S[np.ix_(o[-10:],o[-10:])]))
    print(lab,'よい順10個ずつの群の中の一致',np.round(b,2),'一致と順位の相関',r0.round(2),'最良−最悪のp',np.mean(np.abs(nul)>=abs(d)).round(4))
z=nz(A);test(z@z.T,'回転の曲線')
for p in ('still','move'):
    k=[i for i,x in enumerate(nm) if x.startswith(p)];X=nz(F[:,k].reshape(50,len(k),-1));test(np.einsum('aik,bik->ab',X,X)/len(k),p)
print('A48 の符号(よい順10個ずつ、負の数)',[(A[k,1]<0).sum() for k in np.split(np.argsort(L),5)])
