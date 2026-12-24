"""34 の弱点の点検(計画の外)。34 は五分位ごとに p を自由にしたので b/a の単位がそろわない。ここでは p を錯視ごとに固定。
さらに (b) 等しく見える物理の差 PSE(|s|=.5) (c) 助け側・妨害側を別の係数に (d) 標本どうしの人の重なり"""
import importlib,warnings; warnings.filterwarnings('ignore')
from common import *
a=importlib.import_module('31_ig_rt'); b_=importlib.import_module('32_ig_robust'); g0=a.g0; from scipy.optimize import minimize; from scipy.stats import norm
def fx(c,p,two=False):
    d,s=c.d.values,c.s.values; n=c['count'].values; k=n-c['sum'].values
    def nl(t):
        A=np.exp(t[0]); l=.3/(1+np.exp(-t[1])); q=np.clip(l/2+(1-l)*norm.cdf(A*d**p-A*np.where(s>0,t[2],t[3] if two else t[2])*s),1e-6,1-1e-6); return -(k*np.log(q)+(n-k)*np.log(1-q)).sum()/n.sum()
    return minimize(nl,[1.3,-2,.5,.5],method='L-BFGS-B').x
def job(t):
    nm,i,x=t; x=b_.sl(x,True); x['q']=x.groupby('P').r.transform(lambda v:pd.qcut(v,5,labels=False)); p=np.exp(a.fit(a.cells(x.assign(slow=0))).x[4]); C=[a.cells(x[x.q==k].assign(slow=0)) for k in range(5)]; G=[c.groupby(['d','s'])[['sum','count']].sum().reset_index() for c in C]
    R=[fx(g,p) for g in G]; T=[fx(g,p,True) for g in G]; rng=np.random.RandomState(0); u=x.P.unique(); B=[]
    for _ in range(100):
        w=pd.Series(np.bincount(rng.randint(len(u),size=len(u)),minlength=len(u)),index=u); v=[]
        for k in(0,4): c=C[k]; m=w.loc[c.P].values; v.append(fx(c.assign(sum=c['sum']*m,count=c['count']*m).groupby(['d','s'])[['sum','count']].sum().reset_index().query('count>0'),p)[2])
        B.append(np.log2(max(v[1],1e-3)/max(v[0],1e-3)))
    return dict(set=nm,ill=i,P=len(u),ba=' '.join(f'{r[2]:.2f}' for r in R),PSE=' '.join(f'{max(r[2]*.5,0)**(1/p):.2f}' for r in R),妨害側=' '.join(f'{r[2]:.2f}' for r in T),助け側=' '.join(f'{r[3]:.2f}' for r in T),q5_q1=round(np.log2(max(R[4][2],1e-3)/max(R[0][2],1e-3)),2),lo=round(np.percentile(B,2.5),2),hi=round(np.percentile(B,97.5),2))
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp; c=g0.com().reset_index(drop=True); c=c[c.Dataset!='IllusionGameValidation']; S={k:set(q.P) for k,q in c.groupby('Dataset')}; print('同じ番号の人',{(x[12:],y[12:]):len(S[x]&S[y]) for x in S for y in S if x<y and S[x]&S[y]})
    T=[('val',i,g) for i,g in a.prep(g0.val(),True).groupby('ill')]
    for ds,q in c.groupby('Dataset'):
        if q.P.nunique()>=90: T+=[(ds[12:],i,h) for i,h in a.prep(q,False).groupby('ill')]
    with mp.get_context('fork').Pool(4) as P: R=pd.DataFrame(P.map(job,T,chunksize=1)); R.to_csv(HERE+'ig_curve_check.csv',index=False); print(R.to_string())
