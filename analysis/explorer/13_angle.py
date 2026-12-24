"""局所(σ=1)と大域(σ=5)の勾配の向きの差の分布(コヒーレンス重み, 符号なし)。族ごと。引数なし"""
import importlib
from common import *
F=importlib.import_module('10_families'); d=F.data(); c=abs(np.arange(-87.5,90,5)); u=np.unique(c)
D=d[[f'd{k}' for k in range(36)]].values; A=np.stack([D[:,c==a].sum(1) for a in u],1)
print('角度(度)'.ljust(18),*[f'{int(a-2.5):>5d}' for a in u])
rng=np.random.RandomState(0)
for f in ['not','trick']+[x for x in d[d.grp=='illusion'].fam.value_counts().index if x not in('','other')]:
    s=(d.grp==f) if f in('not','trick') else (d.fam==f)&(d.grp=='illusion'); v=A[s.values]; 
    if len(v)<25: continue
    e=v[:,1:6]/v.sum(1,keepdims=True); pk=u[1+np.argmax(v[:,1:],1)]
    print(f.ljust(14),f'{len(v):4d}',*[f'{x*100:5.1f}' for x in v.mean(0)],f' 0-5度を除く最頻: 中央{np.median(pk):.1f}')
