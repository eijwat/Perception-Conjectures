import numpy as np
z=np.load('data/analysis/seq/div.npz');R=z['R'].astype(float);T=list(z['T']);n=len(R);t=np.triu_indices(n,1);O=[]
for i,a in enumerate(T):
    x=R[:,i].reshape(n,-1);y=np.maximum(x,0);f=lambda q:np.corrcoef(q+1e-12*np.random.default_rng(0).normal(size=q.shape))[t]
    m=(R[:,i,:120]-R[:,i,120:][:,:,[(-p)%6 for p in range(6)]]).reshape(n,-1);c=f(x);O.append((a,np.median(c),(c<0).mean(),np.median(f(y)),(y.std(1)<1e-4).mean(),np.median(f(m)),x.std(1).mean()))
for o in sorted(O,key=lambda o:-o[1]): print(f'{o[0]:9s} 似かた {o[1]:+.2f} 逆の組 {o[2]:.2f} | 出力(0より上) {o[3]:+.2f} 静かな網 {o[4]:.2f} | 左右の差の分 {o[5]:+.2f} | 散らばり {o[6]:.3f}')
