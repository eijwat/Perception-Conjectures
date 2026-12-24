import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from rd import rd; from v3g import groups; import numpy as np,glob,os; from scipy.stats import binom
DV=['Difficulty','Contrast','Coherence','DotDiff','contrast_difference','Ease','DotProportion','Peak_Velocity','Stimulus Peak Velocity (deg/s)','ContrastLevel','Setsize','Contrast_stair','Validity','CTOA']
for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
    a=rd(f); a.setdefault('Subj_idx',a[list(a)[0]]); n=os.path.basename(f)[5:-4]; g=groups(a['Subj_idx']); s,r=a.get('Stimulus'),a.get('Response')
    acc=a.get('Accuracy',a.get('accuracy',a.get('Correct')))
    if acc is None or acc.dtype.kind!='f':
        if s is None or r is None or s.dtype!=r.dtype or len(np.unique(s))>4: print(n,'正誤なし 刺激の種類',None if s is None else len(np.unique(s))); continue
        acc=(s==r)*1.
    if np.nanmax(acc)>1 or len(np.unique(acc[np.isfinite(acc)]))>2: print(n,'正誤が2値でない'); continue
    ok=np.isfinite(acc); ov=[acc[i][ok[i]].mean() for i in g if ok[i].sum()>50]; low=[(str(a['Subj_idx'][i[0]]),round(float(acc[i][ok[i]].mean()),2),int(ok[i].sum())) for i in g if ok[i].sum()>50 and binom.cdf(acc[i][ok[i]].sum(),ok[i].sum(),.5)<1e-4]
    msg=[f'人の正答 {min(ov):.2f}〜{max(ov):.2f}' if ov else '', f'偶然より下の人{low[:4]}' if low and np.mean(ov)>.55 else '']
    for k in DV:
        if k in a and a[k].dtype.kind=='f':
            v=a[k]; u=np.unique(v[np.isfinite(v)]); q=v if len(u)<=12 else np.digitize(v,np.nanquantile(v,[.2,.4,.6,.8])); u=np.unique(q[np.isfinite(q)]); bad=[];rev=0;tot=0
            T=[np.nanmean(acc[q==x]) for x in u]
            for i in g:
                c=[(acc[i][(q[i]==x)&ok[i]].sum(),((q[i]==x)&ok[i]).sum()) for x in u]
                for x,(h,m) in zip(u,c):
                    if m>20:
                        tot+=1
                        if binom.cdf(h,m,.5)<1e-4: bad.append((str(a['Subj_idx'][i[0]]),float(np.round(x,3)),f'{int(h)}/{m}'))
            msg.append(f'{k} 全体{np.round(T,2).tolist()} 偶然より下{len(bad)}/{tot} {bad[:5]}')
    print(n,len(g),' | '.join(m for m in msg if m))
