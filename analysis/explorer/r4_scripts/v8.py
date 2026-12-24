import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from rd import rd; from v3g import groups; import numpy as np,glob,os
def load(f):
    a=rd(f); a.setdefault('Subj_idx',a[list(a)[0]]); s,r=a.get('Stimulus'),a.get('Response'); acc=a.get('Accuracy',a.get('accuracy',a.get('Correct')))
    if acc is None or acc.dtype.kind!='f': acc=(s==r)*1. if s is not None and r is not None and s.dtype==r.dtype and len(np.unique(s))<=4 else None
    if acc is not None and (np.nanmax(acc)>1 or np.nanmean(acc)<.5): acc=None
    return a,groups(a['Subj_idx']),acc
if __name__=='__main__':
    print('横: 人ごとの時間の順位20分位での正答%(平均)。最速→最遅 / 自信の段階(人ごと順位10分位)での正答%')
    for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
        a,g,acc=load(f); n=os.path.basename(f)[5:-4]
        if acc is None: continue
        rt=next((a[k] for k in('RT_dec','RT_decConf') if k in a and a[k].dtype.kind=='f'),None); o=[]
        for v,B in((rt,20),(a.get('Confidence'),8)):
            if v is None or v.dtype.kind!='f': o.append('-'); continue
            T=np.full((len(g),B),np.nan)
            for j,i in enumerate(g):
                k=i[np.isfinite(v[i])&np.isfinite(acc[i])]
                if len(k)<100: continue
                if B==20: b=(np.argsort(np.argsort(v[k]))*B//len(k))
                else: u,b=np.unique(v[k],return_inverse=True); b=b if len(u)<=B else np.minimum((np.argsort(np.argsort(v[k]))*B//len(k)),B-1)
                for x in range(B): 
                    if (b==x).sum()>=(5 if B==20 else 12): T[j,x]=acc[k][b==x].mean()
            m=100*np.nanmean(T,0); o.append(' '.join('--' if not np.isfinite(q) else str(int(round(q))) for q in m))
        print(f'{n:26s}{len(g):4d} | {o[0]} | {o[1]}')
