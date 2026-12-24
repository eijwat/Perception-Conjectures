"""PLAN_RT.md の計算"""
import importlib,sys,warnings; warnings.filterwarnings('ignore')
from common import *
g0=importlib.import_module('30_ig_load'); from scipy.optimize import minimize; from scipy.stats import norm
def prep(x,ms):
    x=x[['P','ill','s','d','err','rt']].copy(); x['d']=x.d.abs(); x['rt']=x.rt*(1 if ms else 1000); x=x[(x.rt>200)&(x.rt<4000)]
    for c in('d','s'): x[c]=x[c]/x.groupby('ill')[c].transform(lambda v:v.abs().max())
    e=x[x.s.abs()<.35].groupby(['P','ill']).err.mean(); bad=e[e>.4].index; x=x[~pd.MultiIndex.from_frame(x[['P','ill']]).isin(bad)]
    x['lr']=np.log(x.rt); x['db']=x.groupby('ill').d.transform(lambda v:pd.qcut(v,4,labels=False,duplicates='drop')); x['sb']=np.sign(x.s)*np.ceil(x.s.abs()*3)
    x['lr0']=x.lr-x.groupby(['P','ill']).lr.transform('mean'); x['r']=x.lr0-x.groupby(['ill','db','sb']).lr0.transform('mean'); x['slow']=(x.r>x.groupby(['P','ill']).r.transform('median')).astype(int); return x
def cells(x): # 十分統計量: 人ごと×(d,s,slow)
    return x.groupby(['P','d','s','slow']).err.agg(['sum','count']).reset_index()
def fit(c,p0=None,w=None):
    d,s,sl=c.d.values,c.s.values,c.slow.values; n=c['count'].values*(1 if w is None else w); k=n-c['sum'].values*(1 if w is None else w)
    def nl(t):
        a=np.exp(t[0:2])[sl]; b=t[2:4][sl]*a; p=np.exp(t[4]); l=.3/(1+np.exp(-t[5:7]))[sl]; q=np.clip(l/2+(1-l)*norm.cdf(a*d**p-b*s),1e-6,1-1e-6); return -(k*np.log(q)+(n-k)*np.log(1-q)).sum()/n.sum()
    return minimize(nl,p0 if p0 is not None else np.array([1.5,1.5,.5,.5,-.4,-2,-2]),method='L-BFGS-B',options=dict(maxiter=400))
def one(t):
    nm,ill,x=t; c=cells(x); r=fit(c).x; u,inv=np.unique(c.P,return_inverse=True); rng=np.random.RandomState(1); B=[]
    cc=c.groupby(['d','s','slow'])[['sum','count']].sum().reset_index(); key=pd.MultiIndex.from_frame(c[['d','s','slow']]); ki=pd.MultiIndex.from_frame(cc[['d','s','slow']]).get_indexer(key)
    for _ in range(100):
        w=np.bincount(rng.randint(len(u),size=len(u)),minlength=len(u))[inv]; q=cc.copy(); q['sum']=np.bincount(ki,c['sum']*w,len(cc)); q['count']=np.bincount(ki,c['count']*w,len(cc)); q=q[q['count']>0]; f=fit(q,r).x; B.append(np.log2(max(f[3],1e-3)/max(f[2],1e-3)))
    # B: 両群共通の当てはめ
    c2=c.copy(); c2['slow']=0; r2=fit(c2).x; a,b,p=np.exp(r2[0]),r2[2],np.exp(r2[4]); ev=a*x.d**p-b*a*x.s; y=x.lr0.values; cor=(x.err==0).values
    # 正答だけ。証拠は x>0 の側。|錯視|の係数を、証拠の柔らかい関数(分位ダミー20)を除いて推定
    z=x[cor].assign(ev=ev[cor],y=y[cor]); z=z[z.ev>0]; z['q']=pd.qcut(z.ev,20,labels=False,duplicates='drop'); o={}
    for lab,h in(('妨害',z[z.s>=0]),('助け',z[z.s<=0])):
        v=(b*a*h.s.abs()); v=v-v.groupby(h.q).transform('mean'); yy=h.y-h.y.groupby(h.q).transform('mean'); g=pd.DataFrame(dict(P=h.P,n=v*yy,m=v*v)).groupby('P').sum(); e=g.n.sum()/g.m.sum(); bb=[(lambda k:g.n.values[k].sum()/g.m.values[k].sum())(rng.randint(len(g),size=len(g))) for _ in range(300)]; o[lab]=(e,*np.percentile(bb,[2.5,97.5]))
    return dict(set=nm,ill=ill,P=x.P.nunique(),n=len(x),ba_fast=r[2],ba_slow=r[3],lr=np.log2(max(r[3],1e-3)/max(r[2],1e-3)),lo=np.percentile(B,2.5),hi=np.percentile(B,97.5),lapF=.3/(1+np.exp(-r[5])),lapS=.3/(1+np.exp(-r[6])),aF=np.exp(r[0]),aS=np.exp(r[1]),p=p,**{f'RT{k}{j}':v[j] for k,v in o.items() for j in range(3)})
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp; v=prep(g0.val(),True); num=v.P.str.extract(r'(\d+)')[0].astype(int); T=[]
    for nm,q in(('発見',v[num%2==1]),('確認',v[num%2==0])): T+=[(nm,i,h) for i,h in q.groupby('ill')]
    if 'com' in sys.argv: 
        c=g0.com(); c=c[c.Dataset!='IllusionGameValidation']; c=c.rename(columns={}); 
        for ds,q in c.groupby('Dataset'):
            if q.P.nunique()>=90: T+=[(ds[12:],i,h) for i,h in prep(q,False).groupby('ill')]
    with mp.get_context('fork').Pool(4) as P: R=pd.DataFrame(P.map(one,T,chunksize=1))
    R.to_csv(HERE+'ig_rt.csv',index=False); print(R.round(3).to_string())
