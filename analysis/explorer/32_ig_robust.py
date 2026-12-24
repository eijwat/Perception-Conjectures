"""31 のAの頑健性(計画の外、結果を見たあと)。(a)残差を刺激の完全な組(d×s)ごとに (b)|s|が中くらい以下だけ (c)試行の前半/後半 (d)最速20%を除く (e)正答と誤答の偏りのない模擬: 証拠が1本のDDM(ドリフトのばらつき・速い当て推量つき)で0になるか (f)出発点型の模擬"""
import importlib,warnings; warnings.filterwarnings('ignore')
from common import *
a=importlib.import_module('31_ig_rt'); g0=a.g0
def sl(x,exact=False):
    x=x.copy(); k=['ill','d','s'] if exact else ['ill','db','sb']; x['r']=x.lr0-x.groupby(k).lr0.transform('mean'); x['slow']=(x.r>x.groupby(['P','ill']).r.transform('median')).astype(int); return x
def q(x): r=a.fit(a.cells(x)).x; return np.log2(max(r[3],1e-3)/max(r[2],1e-3))
def job(t):
    i,x=t; o=dict(ill=i); o['基本']=q(x); o['完全な組']=q(sl(x,True)); o['|s|<.6']=q(sl(x[x.s.abs()<.6])); md=x.groupby('P').trial0.transform('median'); o['前半']=q(sl(x[x.trial0<md])); o['後半']=q(sl(x[x.trial0>=md])); o['最速20%除く']=q(sl(x[x.r>x.groupby('P').r.transform(lambda v:v.quantile(.2))]))
    # 三分位ごとの b/a
    x3=x.copy(); x3['t3']=x3.groupby('P').r.transform(lambda v:pd.qcut(v,3,labels=False)); o['三分位b/a']=[round(a.fit(a.cells(x3[x3.t3==k].assign(slow=0))).x[2],2) for k in range(3)]
    # 模擬
    rng=np.random.RandomState(0); r=a.fit(a.cells(x.assign(slow=0))).x; A,b,p=np.exp(r[0]),r[2],np.exp(r[4]); y=x.sample(min(len(x),16000),random_state=0)
    for lab,vfr,zfr in(('模擬:値のずれだけ',1,0),('模擬:出発点だけ',0,1)):
        B=1.; v=(A*y.d.values**p-vfr*A*b*y.s.values)/1.6+rng.normal(0,.5,len(y)); z=-np.clip(zfr*A*b*y.s.values/3.2,-.9,.9)*B; X=z.copy(); T=np.zeros(len(y)); done=np.zeros(len(y),bool); dt=.01
        for k in range(400):
            X=np.where(done,X,X+v*dt+rng.normal(0,dt**.5,len(y))); T=np.where(done,T,T+dt); done|=abs(X)>=B
        e=(X<0).astype(int); g=rng.rand(len(y))<.05; e[g]=rng.randint(0,2,g.sum()); rt=350+T*300+rng.gamma(4,25,len(y)); rt[g]=rng.uniform(250,450,g.sum())
        w=y.copy(); w['err']=e; w['lr']=np.log(rt); w['lr0']=w.lr-w.groupby('P').lr.transform('mean'); o[lab]=q(sl(w))
    return o
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp; raw=g0.val(); x=a.prep(raw,True); x['trial0']=raw.trial.reindex(x.index); x=x.loc[~x.index.duplicated()] if x.index.duplicated().any() else x
    with mp.get_context('fork').Pool(4) as P: print(pd.DataFrame(P.map(job,list(x.groupby('ill')),chunksize=1)).round(2).to_string())
