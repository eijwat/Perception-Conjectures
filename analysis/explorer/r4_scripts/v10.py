import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); import numpy as np,glob,os; from v8 import load
R=[]; tot=0
for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
    a,g,acc=load(f); n=os.path.basename(f)[5:-4]
    if acc is None or 'Double' in n: continue
    for i in g:
        x=acc[i]; k=np.isfinite(x); x=x[k]; ii=i[k]; N=len(x)
        if N<100: continue
        tot+=1; p=1-x.mean()
        if p<=0 or p>.45: continue
        e=np.r_[0,1-x,0]; d=np.flatnonzero(np.diff(e)); st,en=d[::2],d[1::2]; j=np.argmax(en-st); L=en[j]-st[j]; ex=N*(1-p)*p**L # 期待される回数
        # 20試行の窓での最低の正答
        w=np.convolve(x,np.ones(20),'valid'); 
        if ex<1e-3 or False: R.append((ex,n,a['Subj_idx'][ii[0]],round(1-p,2),N,int(L),int(st[j]),int(w.min())))
R.sort(key=lambda q:q[0]); print('人数',tot,'見つかった人',len(R))
for r in R[:70]: print(f'{r[0]:.1e}',*r[1:])
