"""暗い地 × 彩度/等輝度 のすきまの内訳。背景が一様な絵だけ。族の構成を層別(Mantel-Haenszel)して確かめる"""
import importlib
from common import *
F=importlib.import_module('10_families'); d=F.data(); d=d[d.bgL.notna()&(d.bg_uniform>.6)]
rng=np.random.RandomState(0)
def mh(x,e,o):
    n=d_=0
    for _,g in x.groupby(['K','fam']):
        a=(g[e]&g[o]).sum();b=(g[e]&~g[o]).sum();c=(~g[e]&g[o]).sum();q=(~g[e]&~g[o]).sum();N=len(g); n+=a*q/N; d_+=b*c/N
    return n/d_ if d_ else np.nan
d['dark']=d.bgL<20; d['white']=d.bgL>93; d['mid']=(d.bgL>40)&(d.bgL<70)
d['chro']=d.chroma>30; d['eq']=d.equil.fillna(0)>.3; d['ach']=d.chroma<3
for g in('illusion','not','trick'):
    x=d[d.grp==g]; print(g,len(x),{k:round(x[k].mean(),3) for k in('dark','mid','white')})
    for e in('dark','mid','white'):
        for o in('chro','eq','ach'):
            b=[]; pg=pd.factorize(x.page.astype(str))[0]; ix=pd.Series(range(len(x))).groupby(pg).apply(list).tolist()
            for _ in range(60): k=np.concatenate([ix[q] for q in rng.randint(len(ix),size=len(ix))]); b.append(np.log2(mh(x.iloc[k],e,o)+1e-3))
            print('  ',e,o,f'{x[o][x[e]].mean():.2f} vs {x[o][~x[e]].mean():.2f}  MH log2OR={np.log2(mh(x,e,o)):+.2f} [{np.percentile(b,2.5):+.2f},{np.percentile(b,97.5):+.2f}] n={x[e].sum()}')
