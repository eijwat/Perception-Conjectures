import sys;sys.path.insert(0,'analysis/pairs')
from measure import *
import glob,os
N=sorted(os.path.basename(p)[:-4] for p in glob.glob('data/analysis/pairs/qual5/*.npy'));K=None;V=[]
for d in ('s','qual5'):
    R=[one(q,d)[0] for q in N];K=[k for k in R[0] if k not in ('薄いと遅い','暗いと遅い','逆ファイ','蛇')];V.append(np.array([[o[k] for k in K] for o in R]))
print('網',len(N))
for j,k in enumerate(K): a,b=V[0][:,j],V[1][:,j];print(f'{k:6s} 20ms 中央 {np.median(a):+.3f} 正 {(a>0).mean():.2f} | 5ms 中央 {np.median(b):+.3f} 正 {(b>0).mean():.2f}',' 残る' if max((b>0).mean(),(b<0).mean())>=.95 and np.sign(np.median(a))==np.sign(np.median(b)) else ' 線に届かない')
