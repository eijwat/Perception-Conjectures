import pandas as pd,numpy as np
from scipy.stats import spearmanr
R='data/literature/midd_repo/'
d=pd.read_csv(R+'learning_normalized_metrics.csv');e=pd.read_csv(R+'r10_fixed_eval_epe.csv')
P=d.pivot_table(index=['seed','optimizer_step'],columns='group',values='A');W=(P['3MIDD_207']-P['3MIDD_048'])/2
E=e.groupby(['seed','optimizer_step']).fixed_eval_epe.mean()
def at(lo,hi):
    f=lambda s:s[(s.index.get_level_values(1)>=lo)&(s.index.get_level_values(1)<=hi)].groupby('seed').mean()
    return f(E),f(W)
x,w=at(50000,100000);print('固定した確かめ',spearmanr(x,w));print(pd.DataFrame({'誤差':x,'W':w}).sort_values('誤差').round(4).to_string())
print('参考 段階ごと',[(k,round(float(spearmanr(*at(k-9999,k))[0]),2)) for k in range(10000,100001,10000)])
# 50個を、論文と同じ誤差で
a=pd.read_csv(R+'official50_sintel_epe.csv').fixed_eval_epe.values
D=[np.load(f'data/analysis/same1/n{i:03d}.npz') for i in range(50)];nm=list(D[0]['names']);F=np.stack([q['flow'] for q in D]).astype(float)
dy,dx=np.load('data/analysis/same1/rc.npy').T;r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
T=((F[:,:,0]*(-dy/np.maximum(r,1))-F[:,:,1]*(dx/np.maximum(r,1)))[:,:,m]).mean(-1);A={c:(T[:,nm.index(f'ring{c}o')]-T[:,nm.index(f'ring{c}m')])/2 for c in (48,207)}
v=(A[207]-A[48])/2;print('50個 同じ W、固定15場面の誤差',spearmanr(a,v),'番号順(検証の誤差)',spearmanr(np.arange(50),v),'二つの誤差どうし',spearmanr(a,np.arange(50))[0])
