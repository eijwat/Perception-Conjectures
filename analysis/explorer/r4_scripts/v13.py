import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); import numpy as np,glob,os; from rd import rd; from v8 import load; from scipy.stats import rankdata,binom
# A 向きのデータの偶数遅れ
a=rd('data/gaze/ori/12699374_SD and SZ-dataset-zenodo.csv'); print('列',list(a)); 
for k in list(a)[:14]: print('  ',k,a[k][:16])
w=lambda d:(d+90)%180-90; t,r,o=a['theta'],a['resp'],a['obs']; e=w(r-t); big=np.flatnonzero(np.abs(e)>35); rng=np.random.default_rng(1)
rows={u:np.flatnonzero((o==u)&np.isfinite(r)) for u in np.unique(o)}
for L in range(1,9):
    q=big-L; k=(q>=0); q,b=q[k],big[k]; k=(o[q]==o[b])&np.isfinite(r[q]); q,b=q[k],b[k]
    f=lambda rr:(np.abs(w(r[b]-rr))<10).mean(); base=[f(np.array([r[rng.choice(rows[u])] for u in o[b]])) for _ in range(20)]
    print('遅れ',L,len(b),'前の答えの近く',round(f(r[q]),3),'同じ人の中で入れ替え',round(np.mean(base),3),'±',round(np.std(base),3))
# B 自信が逆の人
print('--- 自信が逆の人 (AUROC2 z<-4)')
nt=0
for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
    a,g,acc=load(f); n=os.path.basename(f)[5:-4]; c=a.get('Confidence')
    if acc is None or c is None or c.dtype.kind!='f' or 'Double' in n: continue
    for i in g:
        i=i[np.isfinite(acc[i])&np.isfinite(c[i])]; y=acc[i]; n1,n0=y.sum(),(1-y).sum()
        if len(i)<100 or n1<15 or n0<15: continue
        nt+=1; R=rankdata(c[i]); _,ct=np.unique(c[i],return_counts=True); T=1-(ct**3-ct).sum()/(len(i)**3-len(i)); 
        if T<=0: continue
        U=R[y==1].sum()-n1*(n1+1)/2; zz=(U-n1*n0/2)/np.sqrt(n1*n0*(len(i)+1)/12*T)
        if zz<-3.5:
            h=len(i)//2; print(n,a['Subj_idx'][i[0]],'試行',len(i),'正答',round(y.mean(),2),'AUC',round(U/n1/n0,3),'z',round(zz,1),'自信ごと',[(round(float(u),2),int((c[i]==u).sum()),round(float(y[c[i]==u].mean()),2)) for u in np.unique(c[i])[:6]])
print('調べた人',nt)
# C 気づき0
print('--- 気づきの最低段階での正答')
for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
    n=os.path.basename(f)[5:-4]
    if not any(q in n for q in('Jachs','Mei','Siedlecka','Skora')): continue
    a,g,acc=load(f); c=a.get('Confidence')
    if acc is None or c is None or c.dtype.kind!='f': continue
    lo=np.nanmin(c); v=[(acc[i][(c[i]==lo)&np.isfinite(acc[i])].sum(),((c[i]==lo)&np.isfinite(acc[i])).sum()) for i in g]; v=[(h,m) for h,m in v if m>=30]; p=[h/m for h,m in v]; print(n,'人',len(v),np.round(np.sort(p),2).tolist()[:30],'下に外れた人',sum(binom.cdf(h,m,.5)<.001 for h,m in v))
