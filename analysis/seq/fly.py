import numpy as np,glob,os
z=np.load('data/analysis/seq/div45.npz');R=z['R'].astype(float);T=list(z['T']);N=list(z['N']);q=np.load('data/analysis/seq/seq.npz');m=q['mir'];cc=np.where(np.arange(len(m))<m)[0];ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)])
r=R[0,T.index('R8')].ravel();S={'L1':-1,'L2':-1,'L3':-1,'Mi9':-1,'Tm1':-1,'Tm2':-1,'Tm9':-1,'Mi1':1,'Tm3':1,'Mi4':1};C=np.array([[s*np.corrcoef(R[i,T.index(t)].ravel(),r)[0,1] for t,s in S.items()] for i in range(len(N))]);sc=(C>.2).sum(1)
print('網',len(N),'合う割合',dict(zip(S,(C>.2).mean(0).round(2))),'点数',np.bincount(sc,minlength=11));Y=[]
for n in N: f=np.load(f'data/analysis/seq/out/{n}.npz');P=DD@f['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);v=(f['A']*P[0]).sum(-1);Y.append(((v-v[:,m])/2)[:,cc])
Y=np.array(Y);rng=np.random.default_rng(0);t=lambda C,i:np.median(C[np.ix_(i,i)][np.triu_indices(len(i),1)])
for th in (8,9,10):
    hi=np.where(sc>=th)[0]
    if len(hi)<5: print(th,'以上は',len(hi),'網だけ');continue
    for w in (0,1):
        C2=np.corrcoef(Y[:,w]);a=t(C2,hi);lo=np.where(sc<th)[0];nul=[t(C2,rng.permutation(len(N))[:len(hi)]) for _ in range(1000)];print(f'点数{th}以上 {len(hi)}網 幅{w+1}: 似かた {a:+.2f} 低い網 {t(C2,lo):+.2f} p {(np.array(nul)>=a).mean():.3f}')
