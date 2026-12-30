"""錯視が出るか。公開50と前40だけ(新40は開かない)。"""
import sys;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import spearmanr
P=[f'p{i:02d}' for i in range(50)];A4=[f'n{i:02d}' for i in list(range(4,24))+list(range(44,64))]
import os;ok=[[q for q in g if os.path.exists(f'data/analysis/pairs/s/{q}.npy')] for g in (P,A4)]
for lab,g in zip(('公開50','前40'),ok):
    n,V,h,_=M(g);print(lab,len(g))
    for j,k in enumerate(n): print(f'  {k:8s} 中央 {np.median(V[:,j]):8.3f} 四分位 {np.quantile(V[:,j],.25):8.3f} {np.quantile(V[:,j],.75):8.3f} 正の割合 {(V[:,j]>0).mean():.2f} 半分どうし {spearmanr(h[0,:,j],h[1,:,j])[0]:.2f}')
