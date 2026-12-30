"""SIL2 の確かめ(新40で一度だけ)。"""
import numpy as np,glob
from math import comb
D='data/analysis/silence/s2c/';T=open(D+'types.txt').read().split('\n');fs=sorted(glob.glob(D+'n*.npz'));n=len(fs);Z=[np.load(p) for p in fs];S=np.stack([z['S'] for z in Z]).astype(float);M=np.stack([z['M'] for z in Z]).astype(float).sum(3)
q=S.sum(3).reshape(n,len(T),3,3);s=(q[:,:,:,0]-q[:,:,:,1]).mean(2)/2;sg=np.sign(s[:,:1]);B=np.random.default_rng(1).integers(0,n,(5000,n))
r=lambda b:(sg*s)[b].sum(0)/abs(s[b,0]).sum();m=lambda b:(M[b].sum(0)/M[b][:,0].sum(0));a=np.arange(n);print('網',n)
for i in range(1,len(T)):
    k=int((sg*s<sg*s[:,:1])[:,i].sum());p=min(1,2*sum(comb(n,j) for j in range(max(k,n-k),n+1))/2**n);d=[r(b)[i]-m(b)[i,:2].mean() for b in B];print(f'{T[i]}: 蛇が減った網 {k}/{n} ({k/n:.2f}, p {p:.1e}) 残った蛇 {r(a)[i]:.2f} 残った本物 {m(a)[i,:2].mean():.2f} 遅い.5 {m(a)[i,2]:.2f} 薄い {m(a)[i,3]:.2f} 差 {r(a)[i]-m(a)[i,:2].mean():+.2f} 95%幅',np.percentile(d,[2.5,97.5]).round(2))
