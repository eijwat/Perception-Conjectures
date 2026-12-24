"""G01 の細かい点検(探索的)。d×s の同じ条件と、同じブロックの前半・後半の中で反応時間の順位をつけ、最も速い側を細かく分ける。使い方: プロジェクトの根で実行"""
import sys,importlib,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from multiprocessing import Pool
sys.path[:0]=['analysis','analysis/explorer']; import main_g01_check as M; L=M.L
ED=[0,.02,.05,.1,.2,.4,.6,.8,.9,.95,1.0001]
def prep(g):
    if g.rt.median()<20: g=g.assign(rt=g.rt*1000)
    g=g[(g.rt>150)&(g.rt<5000)].copy(); g['d']=g.d.abs()
    bad=g[g.s.abs()<=g.s.abs().quantile(.3)].groupby('P').err.mean(); g=g[g.P.isin(bad.index[bad<.4])]
    g['d']/=g.d.max(); g['s']/=g.s.abs().max(); l=np.log(g.rt); g['z']=(l-l.groupby(g.P).transform('mean'))/l.groupby(g.P).transform('std')
    g['db']=pd.qcut(g.d,6,labels=False,duplicates='drop'); g['sb']=pd.cut(g.s,[-1.01,-.6,-.2,.2,.6,1.01],labels=False)
    g['half']=g.trial>g.groupby(['P','block']).trial.transform('median')
    g['r']=g.groupby(['db','sb','half']).z.rank(pct=True); g['ok']=1-g.err; return g
def job(t):
    n,ill,g,p=t; g=prep(g); g['q']=pd.cut(g.r,ED,labels=False,include_lowest=True); out=[]; ms=[]; uP=g.P.unique(); rng=np.random.default_rng(0); ci=[]
    for q,x in g.groupby('q'):
        c=x.groupby(['d','s'],as_index=False).agg(k=('ok','sum'),n=('ok','size')); f=lambda c:(lambda r:r.x[1]/np.exp(r.x[0]))(M.fit(c.d.values,c.s.values,c.k.values,c.n.values,p)); out.append(f(c)); ms.append(int(x.rt.median()))
        if q<3:
            G=dict(tuple(x.groupby('P'))); B=[]
            for _ in range(40):
                y=pd.concat([G[a] for a in rng.choice(list(G),len(G))]); B.append(f(y.groupby(['d','s'],as_index=False).agg(k=('ok','sum'),n=('ok','size'))))
            ci.append('[%.2f,%.2f]'%tuple(np.percentile(B,[2.5,97.5])))
    acc=g[g.sb==2].groupby('q').ok.mean().round(2).tolist()
    return f"{n:16s}{ill:18s} b/a {np.round(out,2).tolist()}  最速3つの区間 {ci}  ms {ms}  錯視ほぼ0の正答率 {acc}"
if __name__=='__main__':
    PW={'Müller-Lyer':1,'MullerLyer':1,'White':1,'Poggendorff':.5}
    v,c=L.val(),L.com(); T=[('val',i,g,PW.get(i,.75)) for i,g in v.groupby('ill')]; c=c[~c.Dataset.str.contains('alid')]; T+=[(str(d)[:15],i,g,PW.get(i,.75)) for (d,i),g in c.groupby(['Dataset','ill']) if g.P.nunique()>=90]
    with Pool(4) as P: print('\n'.join(P.imap(job,T)))
