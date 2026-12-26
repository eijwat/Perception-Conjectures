"""50個の網の答えの一致。教えた動きと、教えていない止まった図。"""
import numpy as np,glob
fs=sorted(glob.glob('data/analysis/same1/n*.npz'));D=[np.load(f) for f in fs];nm=list(D[0]['names']);F=np.stack([d['flow'] for d in D]).astype(float)  # 網,図,2,721
print('網',len(F));F0=F-F[:,:1];g=lambda p:[i for i,n in enumerate(nm) if n.startswith(p)]
def z(x): x=x.reshape(*x.shape[:2],-1);x=x-x.mean(-1,keepdims=True);return x/np.linalg.norm(x,axis=-1,keepdims=True)
Z=z(F0);n=len(Z);C=np.einsum('aik,bjk->abij',Z,Z);iu=np.triu_indices(n,1)
for lab in ('ring','still','move'):
    k=g(lab);same=np.array([C[iu[0],iu[1],i,i].mean() for i in k]);dif=np.mean([C[iu[0],iu[1],i,j].mean() for i in k for j in k if i!=j])
    # 平均の場でどれだけ言えるか(1つ抜き)
    lo=[np.dot(Z[a,i],(m:=np.delete(Z[:,i],a,0).mean(0))/np.linalg.norm(m)) for a in range(n) for i in k]
    mag=np.sqrt((F0[:,k]**2).sum(2).mean(-1))
    print(lab,'同じ図・ちがう網',same.mean().round(3),'図ごと',same.round(2).min(),same.round(2).max(),'| ちがう図',dif.round(3),'| 残りの平均との相関',np.mean(lo).round(3),'| 大きさ',np.median(mag).round(4),'網の間の幅(10-90%)',np.percentile(mag.mean(1),[10,90]).round(4))
k,m=g('still'),g('move')
print('同じ模様の 止まった図と動く図',np.mean([C[iu[0],iu[1],i,j].mean() for i,j in zip(k,m)]).round(3),'同じ網の中',np.mean([C[a,a,i,j] for a in range(n) for i,j in zip(k,m)]).round(3))
