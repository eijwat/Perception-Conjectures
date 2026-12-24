"""双位相の地図と、色の波が明るさの波に対して直角(quadrature)かどうか"""
import glob
from common import *
from scipy import stats
F=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'biph_*.csv'))]); m=load_meta(); m['i']=np.arange(len(m)); d=m.merge(F,on='i'); d=d[(d.frames<=1)&d.S48.notna()].copy(); d['page']=d.page.fillna(d.picture).astype(str)
rng=np.random.RandomState(0)
def ci(x,f,n=300):
    x=x[x[f].notna()]; g=x.groupby('page')[f].agg(['sum','count']).values
    if len(g)<6: return (np.nan,)*3+(len(x),)
    b=[(lambda q:q[:,0].sum()/q[:,1].sum())(g[rng.randint(len(g),size=len(g))]) for _ in range(n)]; return x[f].mean(),*np.percentile(b,[2.5,97.5]),len(x)
for T in(48,128):
    d[f'psi{T}']=np.degrees(np.arctan2(d[f'A{T}'],d[f'S{T}'])); 
    for c in'ab': d[f'q{c}{T}']=np.hypot(d[f'{c}in{T}'],d[f'{c}qu{T}']); d[f'ph{c}{T}']=d[f'{c}qu{T}'].abs()
d['xA']=d.A48-d.A48_scr; d['posS']=(d.S48>.3)*1.; d['negS']=(d.S48<-.3)*1.
fam=['not']+[f for f in d[d.grp=='illusion'].fam.value_counts().index if f not in('','other')]; R=[]
for s in fam:
    for K in(0,1):
        x=d[(d.K==K)&((d.grp=='not') if s=='not' else (d.grp=='illusion')&(d.fam==s))]
        if len(x)<25: continue
        r=dict(fam=s,K=K,n=len(x))
        for f in('S48','xA','posS','negS','bin48','bqu48','ain48','aqu48','phb48','pha48','S128','A128'):
            v=ci(x,f); r[f]=v[0]; r[f+'_ci']=f'[{v[1]:.2f},{v[2]:.2f}]'; 
        r['ncol']=int(x.bqu48.notna().sum()); R.append(r)
R=pd.DataFrame(R); R.round(3).to_csv(HERE+'biphase_by_family.csv',index=False)
print(R[['fam','K','n','S48','S48_ci','xA','xA_ci','posS','negS','S128','A128']].round(2).to_string()); print(R[R.ncol>=20][['fam','K','ncol','bin48','bqu48','bqu48_ci','phb48','phb48_ci','ain48','aqu48','aqu48_ci','pha48']].round(2).to_string())
