"""PLAN_RT.md の C と D"""
import importlib,sys,warnings; warnings.filterwarnings('ignore')
from common import *
a=importlib.import_module('31_ig_rt'); g0=a.g0; from scipy.optimize import minimize; from scipy.stats import norm
def person(t):
    (P,ill,bl),d,s,err,p,m=t
    def nl(t):
        q=np.clip(.02+.96*norm.cdf(np.exp(t[0])*d**p-t[1]*s),1e-6,1); q=np.where(err==1,1-q,q); return -np.log(q.clip(1e-6)).sum()+.5*((t[0]-m[0])/.6)**2+.5*((t[1]-m[1])/(1.0*abs(m[1])+1e-3))**2
    r=minimize(nl,m,method='Nelder-Mead',options=dict(maxiter=300)).x; return P,ill,bl,r[0],r[1]/np.exp(r[0]),err[s>0].mean(),err[s<=0].mean()
def factor(pool):
    raw=g0.val(); x=a.prep(raw,True); x['bl']=(raw.trial.reindex(x.index)>raw.groupby(['Participant','ill']).trial.transform('median').reindex(x.index)).astype(int); ps={i:a.fit(a.cells(g.assign(slow=0))).x for i,g in x.groupby('ill')}; T=[]
    for (P,i,b),g in x.groupby(['P','ill','bl']): r=ps[i]; T.append(((P,i,b),g.d.values,g.s.values,g.err.values,np.exp(r[4]),(r[0],r[2]*np.exp(r[0]))))
    R=pd.DataFrame(pool.map(person,T,chunksize=50),columns=['P','ill','bl','loga','ba','einc','econ']); rt=x.groupby(['P','ill','bl']).lr.mean().reset_index(); R=R.merge(rt,on=['P','ill','bl']); R.to_csv(OUT+'ig_person.csv',index=False)
    I=sorted(R.ill.unique()); rng=np.random.RandomState(0)
    def mat(q,c,v):
        W=[q[q.bl==b].pivot(index='P',columns='ill',values=c)[I].rank().loc[lambda z:z.index] for b in(0,1)]; k=W[0].index.intersection(W[1].index); A,B=W[0].loc[k],W[1].loc[k]
        if v is not None: k=k[v[v<len(k)]]; A,B=W[0].loc[k],W[1].loc[k]
        M=np.array([[A[i].reset_index(drop=True).corr(B[j].reset_index(drop=True)) for j in I] for i in I]); rel=np.diag(M).clip(.05); D=(M+M.T)/2/np.sqrt(np.outer(rel,rel)); return M,D
    for c in('einc','econ','loga','ba','lr'):
        M,D=mat(R,c,None); iu=np.triu_indices(len(I),1); bs=[np.median(mat(R,c,rng.randint(0,256,256))[1][iu]) for _ in range(40)]; print(c.ljust(5),'信頼性の中央',round(np.median(np.diag(M)),2),'錯視間(素)',round(np.mean(((M+M.T)/2)[iu]),2),'補正後 中央',round(np.median(D[iu]),2),np.percentile(bs,[2.5,97.5]).round(2))
        if c=='ba': print(pd.DataFrame(D,I,I).round(2).to_string()); print('信頼性',dict(zip(I,np.diag(M).round(2))))
    # 誤答率から鋭さを除く: 誤答率 ~ loga(別ブロック)
def prev(pool):
    T=[]
    for nm,raw,ms in(('val',g0.val(),True),('com',g0.com().query("Dataset!='IllusionGameValidation'").reset_index(drop=True),False)):
        raw['ps']=raw.groupby(['P','ill','block']).s.shift(1); raw['pe']=raw.groupby(['P','ill','block']).err.shift(1); raw['pt']=raw.groupby(['P','ill','block']).trial.shift(1); x=a.prep(raw,ms); x=x.join(raw[['ps','pt','trial','pe']]); x=x[(x.trial-x.pt==1)&(x.ps.abs()>0)]; x['slow']=(x.ps>0).astype(int); T+=[(nm,i,g) for i,g in x.groupby('ill')]
    R=pd.DataFrame(pool.map(a.one,T,chunksize=1)); print(R[['set','ill','P','n','ba_fast','ba_slow','lr','lo','hi']].round(3).to_string())
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp
    with mp.get_context('fork').Pool(4) as P:
        factor(P); prev(P)
