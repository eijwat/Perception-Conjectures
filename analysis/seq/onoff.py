import numpy as np,glob,os
z=np.load('data/analysis/seq/seq.npz');m=z['mir'];R=z['R'];cc=np.where(np.arange(len(m))<m)[0];ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);fs=sorted(glob.glob('data/analysis/seq/out/*.npz'));n=len(fs);t=np.triu_indices(n,1);med=lambda q:(np.median(np.corrcoef(q)[t]).round(2),(np.corrcoef(q)[t]<0).mean().round(2))
F=[np.load(p) for p in fs];Y={}
for nm,k in (('T4',slice(0,4)),('T5',slice(4,8)),('両方',slice(0,8))):
    q=[]
    for f in F: P=DD@f['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);v=(f['A'][:,:,k]*P[0,k]).sum(-1);nf=np.mean((f['P'][:,k]*(DD.T@P[:,k])).sum(1));q.append(((v-v[:,m])/2)[:,cc]/max(nf,1e-6))
    q=np.array(q);ok=np.isfinite(q).all((1,2))&(q.std((1,2))<1e3);Y[nm]=q
    # 矢印を使わず、型ごとの左右差
    for w in (0,1): print(nm,'幅',w+1,'錯視の似かた・逆の組',med(q[:,w]),'大きさ',np.median(abs(q[:,w])).round(3))
A=np.array([f['A'] for f in F]).astype(float);D=(A-A[:,:,m])[:,:,cc]/2;O=[f'T{a}{b}' for a in (4,5) for b in 'abcd']
for i,o in enumerate(O): x=D[:,:,:,i];s=[med(x[:,w][x[:,w].std(1)>1e-6]) if 0 else np.median((lambda C:C[np.triu_indices(len(C),1)])(np.corrcoef(x[:,w][x[:,w].std(1)>1e-6]))).round(2) for w in (0,1)];print(o,'左右差だけの似かた 幅1,2',*s)
