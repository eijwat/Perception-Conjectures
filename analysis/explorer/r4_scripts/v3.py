import sys; S='/tmp/claude-1000/s/935508698358/scratchpad/explorer/'; sys.path.insert(0,S); from rd import rd; import numpy as np,glob,os
def groups(s):
    u,i=np.unique(s,return_inverse=True); return [np.nonzero(i==k)[0] for k in range(len(u))]
def ac(X,m): # 人ごとに ゆっくりした流れを引いた自己相関 lag1..m
    o=[]
    for x in X:
        x=x.copy(); 
        if len(x)<4*m or np.isfinite(x).mean()<.7 or np.nanstd(x)==0: continue
        f=np.isfinite(x); y=np.where(f,x-np.nanmean(x),0); o.append([np.dot(y[l:],y[:-l])/np.dot(y,y)*len(y)/(len(y)-l) for l in range(1,m+1)])
    return np.array(o)
M=64
for f in sorted(glob.glob('data/gaze/confdb/*.csv')):
    a=rd(f); a.setdefault('Subj_idx',a[list(a)[0]]); n=os.path.basename(f)[5:-4]; g=groups(a['Subj_idx']); out=[]
    rt=next((k for k in('RT_dec','RT_decConf','RT_stop') if k in a),None)
    for lab,v in(('答',a.get('Response')),('自信',a.get('Confidence')),('時間',np.log(np.maximum(a[rt],.05)) if rt and a[rt].dtype.kind=='f' else None),('刺激',a.get('Stimulus'))):
        if v is None or v.dtype.kind!='f': continue
        A=ac([v[i] for i in g],M)
        if len(A)<8: continue
        m=A.mean(0); se=A.std(0)/len(A)**.5
        loc=np.array([m[l]-np.mean([m[j] for j in range(max(1,l-4),min(M,l+5)) if j!=l]) for l in range(2,M)]); z=loc/se[2:M]; top=np.argsort(-np.abs(z))[:3]; t=[(int(l)+3,round(float(m[l+2]),3),round(float(z[l]),1)) for l in top if abs(z[l])>4.2]
        if t: out.append(f'{lab}:{t}')
    print(n,len(g),'|',' '.join(out)) if out else None
