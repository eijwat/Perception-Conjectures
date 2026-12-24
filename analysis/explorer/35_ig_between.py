"""PLAN_RT.md の E"""
import importlib,warnings; warnings.filterwarnings('ignore')
from common import *
a=importlib.import_module('31_ig_rt'); f3=importlib.import_module('33_ig_factor'); g0=a.g0; from scipy.stats import spearmanr
def run(nm,x,raw,pool):
    x['bl']=(raw.trial.reindex(x.index)%2).astype(int); ps={i:a.fit(a.cells(g.assign(slow=0))).x for i,g in x.groupby('ill')}; T=[]
    for (P,i,b),g in x.groupby(['P','ill','bl']):
        if (g.s>0).sum()>5 and (g.s<=0).sum()>5: r=ps[i]; T.append(((P,i,b),g.d.values,g.s.values,g.err.values,np.exp(r[4]),(r[0],r[2]*np.exp(r[0]))))
    R=pd.DataFrame(pool.map(f3.person,T,chunksize=100),columns=['P','ill','bl','loga','ba','einc','econ']).merge(x.groupby(['P','ill','bl']).lr.mean().reset_index(),on=['P','ill','bl'])
    for i,g in R.groupby('ill'):
        w=g.pivot(index='P',columns='bl',values=['ba','lr']).dropna(); r=[spearmanr(w[('ba',k)],w[('lr',1-k)])[0] for k in(0,1)]; rel=spearmanr(w[('ba',0)],w[('ba',1)])[0]; n=len(w); m=np.mean(r); print(nm.ljust(14),i.ljust(20),n,f'相関 {m:+.3f} [{np.tanh(np.arctanh(m)-1.96/n**.5):+.2f},{np.tanh(np.arctanh(m)+1.96/n**.5):+.2f}] 錯視量の信頼性 {rel:.2f}')
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as P:
        v=g0.val(); run('val',a.prep(v,True),v,P); c=g0.com().reset_index(drop=True)
        for ds,q in c.groupby('Dataset'):
            if ds!='IllusionGameValidation' and q.P.nunique()>=90: run(ds[12:],a.prep(q,False),q,P)
