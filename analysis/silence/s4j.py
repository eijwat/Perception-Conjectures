import numpy as np,glob,os
from math import comb
D='data/analysis/silence/s4/';T=open(D+'types.txt').read().split('\n');fs=sorted(glob.glob(D+'*.npz'));N=[os.path.basename(p)[:-4] for p in fs];n=len(N);Z=[np.load(p) for p in fs];S=np.stack([z['S'] for z in Z]).astype(float).sum(3);M=np.stack([z['M'] for z in Z]).astype(float).sum(3);A=np.stack([z['A'] for z in Z]).astype(float)
g1=set(range(4,24))|set(range(44,64));G=np.array(['公50' if q[0]=='p' else '前40' if int(q[1:]) in g1 else '新40' for q in N]);print('網',n,{g:int((G==g).sum()) for g in ('公50','前40','新40')})
q=S.reshape(n,len(T),3,3);s=(q[:,:,:,0]-q[:,:,:,1]).mean(2)/2;sg=np.sign(s[:,:1]);B=np.random.default_rng(3).integers(0,n,(5000,n));r=lambda b:(sg*s)[b].sum(0)/abs(s[b,0]).sum();m=lambda b:M[b].sum(0)/M[b][:,0].sum(0);a=np.arange(n)
rb=np.stack([r(b)-m(b)[:,:2].mean(1) for b in B])
for i in range(1,len(T)):
    k=((sg*s)<(sg*s[:,:1]))[:,i];c=int(k.sum());p=min(1,2*sum(comb(n,j) for j in range(max(c,n-c),n+1))/2**n)
    print(f'{T[i]:12s} 蛇が減った網 {k.mean():.2f} (p {p:.0e}) 残った蛇 {r(a)[i]:.2f} 本物 {m(a)[i,:2].mean():.2f} 薄い {m(a)[i,3]:.2f} 差の幅',np.percentile(rb[:,i],[2.5,97.5]).round(2),*[f'{g} {k[G==g].mean():.2f}/{r(np.where(G==g)[0])[i]:.2f}' for g in ('公50','前40','新40')])
for nm,j in (('光がつく',1),('消える',2)):
    f=A[:,:,33+j]-A[:,:,33];
    for w,sl in (('T4',slice(0,4)),('T5',slice(4,8))): x=f[:,:,sl].mean(2);print(nm,w,'C3を止めて増えた網',(x[:,1]>x[:,0]).mean().round(2),'中央',np.median(x[:,0]).round(4),'→',np.median(x[:,1]).round(4))
