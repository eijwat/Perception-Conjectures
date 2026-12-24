"""錯視の量 b/a を、刺激の完全な組の中での反応時間の五分位ごとに(計画の外の記述)。com は4標本別々、val は10錯視"""
import importlib,warnings; warnings.filterwarnings('ignore')
from common import *
a=importlib.import_module('31_ig_rt'); g0=a.g0; b_=importlib.import_module('32_ig_robust')
def job(t):
    nm,i,x=t; x=b_.sl(x,True); x['q']=x.groupby('P').r.transform(lambda v:pd.qcut(v,5,labels=False)); rng=np.random.RandomState(0); o=[]
    for k in range(5):
        y=x[x.q==k].assign(slow=0); c=a.cells(y); r=a.fit(c).x; u=c.P.unique(); gc={p:g for p,g in c.groupby('P')}; B=[]
        for _ in range(30): cc=pd.concat([gc[p] for p in rng.choice(u,len(u))]).groupby(['d','s','slow'])[['sum','count']].sum().reset_index(); B.append(a.fit(cc,r).x[2])
        o.append((np.exp(y.lr.mean()),r[2],np.std(B)))
    return dict(set=nm,ill=i,P=x.P.nunique(),**{f'q{k+1}':f'{v[1]:.2f}±{1.96*v[2]:.2f}' for k,v in enumerate(o)},RT=' '.join(f'{v[0]:.0f}' for v in o))
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp; T=[('val',i,g) for i,g in a.prep(g0.val(),True).groupby('ill')]; c=g0.com().reset_index(drop=True)
    for ds,q in c.groupby('Dataset'):
        if ds!='IllusionGameValidation' and q.P.nunique()>=90: T+=[(ds[12:],i,h) for i,h in a.prep(q,False).groupby('ill')]
    with mp.get_context('fork').Pool(4) as P: R=pd.DataFrame(P.map(job,T,chunksize=1)); R.to_csv(HERE+'ig_curve.csv',index=False); print(R.to_string())
