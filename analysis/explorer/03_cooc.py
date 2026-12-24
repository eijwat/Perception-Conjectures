"""カテゴリーの組み合わせのすきま: 期待数(周辺度数から)と観測数。引数なし"""
from common import *
import json
m=load_meta(); m=m[m.grp=='illusion']; C=list('GLCMDKAIFR')
R=[]
for k in(-1,0,1):
    d=m if k<0 else m[m.K==k]; s=d.categories.fillna('').str.split(';').map(set); B=np.array([[c in x for c in C] for x in s])
    # ラベル数を固定した並べ替え(行和・列和をほぼ保つ curveball の代わりに、行和条件つきの独立期待値を反復比例で)
    n=B.sum(1); multi=B[n==2]; N2=len(multi)
    w=multi.sum(0)/ (2*N2)
    # n=2 の絵だけで、対の期待 = N2*2 p_i p_j/(1-sum p^2) を周辺一致まで反復
    p=w.copy()
    for _ in range(500):
        E=np.outer(p,p); np.fill_diagonal(E,0); E/=E.sum(); p*=(w/np.maximum(E.sum(1),1e-12)); p/=p.sum()
    E=np.outer(p,p);np.fill_diagonal(E,0);E=E/E.sum()*N2*2
    O=multi.T.astype(int)@multi.astype(int)
    for a in range(10):
        for b in range(a+1,10): R.append(dict(K=k,pair=C[a]+C[b],obs=int(O[a,b]),exp=round(E[a,b],1),N2=N2))
r=pd.DataFrame(R).pivot(index='pair',columns='K',values=['obs','exp']); r.columns=[f'{a}_{ {-1:"all",0:"nonK",1:"K"}[b]}' for a,b in r.columns]
from scipy.stats import poisson
r['log2ratio']=np.log2((r.obs_all+.5)/(r.exp_all+.5)); r['p_low']=poisson.cdf(r.obs_all,r.exp_all); r['p_high']=poisson.sf(r.obs_all-1,r.exp_all)
r=r.sort_values('log2ratio'); r.to_csv(HERE+'cooc_pairs.csv'); print(r.round(3).to_string())
