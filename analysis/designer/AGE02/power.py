"""判定の規則の点検: ゆれ s と網の数ごとに、本当の効き目を決めて規則を1000回走らせ、どの答えが出るかを数える。対照4つのゆれも同じ s と仮定(独立)。"""
import numpy as np
g=np.random.default_rng(0)
def run(n,s,w,c,T=1000):
    r={}
    for _ in range(T):
        x=w+s*g.normal(size=n);C=c+s*g.normal(size=(5,n));B=g.integers(0,n,(400,n));ci=lambda v:np.percentile(np.median(v[B],1),[2.5,97.5]);l,u=ci(x);M=np.median(x)
        a='落' if u<0 and M<=-.2 else '強まる' if l>0 and M>=.2 else '変わらない' if l>-.2 and u<.2 else '不明'
        if a=='落':
            e=[(np.median(x-k),*ci(x-k)) for k in C];a='特有' if all(q[2]<0 and q[0]<=-.2 for q in e) else '特有でない' if any(q[1]>-.2 for q in e) else '落ちた(特有は不明)'
        r[a]=r.get(a,0)+1
    return {k:round(v/T,2) for k,v in sorted(r.items(),key=lambda t:-t[1])}
for n,s in ((20,.2),(20,.35),(20,.5),(40,.35),(40,.5),(40,.7)):
    print('網',n,'s',s);[print('   ',t,run(n,s,w,c)) for t,w,c in (('本当は変化なし',0,0),('蛇だけ -.5',-.5,0),('全部 -.5',-.5,-.5),('全部 -.3',-.3,-.3))]
