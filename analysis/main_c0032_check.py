"""メインによる C0032 の独立の点検。仮説AIのコードは使わない。入力: data/literature/figshare_3804318(再配布しない)。
標準の向きが + になるように、灰1<灰2 へ折り返す(原著 R と同じ約束)。"""
import numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from scipy.stats import ttest_1samp
from scipy.optimize import least_squares
d=pd.read_excel('data/literature/figshare_3804318/rawDataAnonymised.xlsx').dropna(subset=['id','v_end','grey11','grey21'])
d['v']=np.where(d.direction.str.strip()=='l',d.v_end,-d.v_end); f=d.grey11>d.grey21
d.loc[f,'v']*=-1; d['a']=d[['grey11','grey21']].min(axis=1).round(3); d['b']=d[['grey11','grey21']].max(axis=1).round(3)
print('人ごとの条件数',d.groupby('id').apply(lambda g:g[['a','b']].drop_duplicates().shape[0]).value_counts().to_dict(),'人数',d.id.nunique())
g=d[d.id.between(10,20)]; T=g.pivot_table(index='id',columns=['a','b'],values='v'); print(T.shape,'欠け',int(T.isna().sum().sum()))
def show(n,x): t=ttest_1samp(x,0); print(f'{n:26s} 平均{x.mean():+.2f} 95%[{t.confidence_interval()[0]:+.2f},{t.confidence_interval()[1]:+.2f}] 正{(x>0).sum()}/{len(x)}')
for c in T.columns: show(str(c)+(' つり合い' if abs(sum(c)-1)<.02 else ''),T[c])
cols=list(T.columns); near=lambda c:min(cols,key=lambda k:abs(k[0]-c[0])+abs(k[1]-c[1]))
seen=set()
for c in cols:
    q=near((1-c[1],1-c[0]))
    if abs(q[0]-1+c[1])+abs(q[1]-1+c[0])<.02 and q!=c and (q,c) not in seen:
        seen.add((c,q)); show(f'偶 {c}{q}',(T[c]+T[q])/2); show('  奇',(T[c]-T[q])/2)
# 奇だけ+べき p: 生理的な圧縮(p<=1)で合うか
Y=T.mean().values; S=np.maximum(T.std(ddof=1).values/len(T)**.5,.03); A=np.array(cols)
def model(q,p,even):
    k=np.exp(q[0]); a,b=A[:,0]**p,A[:,1]**p; h=lambda z:np.tanh(k*z); o=h(b)-h(a)+h(1-b)-h(1-a); return q[1]*o+(q[2]*(b-a)*(1-b+a) if even else 0)
def chi(p,even): return min((2*least_squares(lambda q:(model(q,p,even)-Y)/S,[k0,s,0][:3]).cost for k0 in(-1,0,1,2,3) for s in(.5,-.5)))
print('p     ',P:=[.33,.5,.7,1,1.5,2,2.5,3]); print('奇だけ',[round(chi(p,0)) for p in P]); print('偶+奇 ',[round(chi(p,1)) for p in P])
