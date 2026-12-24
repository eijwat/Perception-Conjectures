"""メインによる E01 の点検: 明暗の量のかたより(L の歪度と、中央値の位置)をそろえても族の差が残るか。"""
import sys,glob,importlib,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/deephp/Claude/Perception-Conjectures/analysis/explorer')
import numpy as np,pandas as pd
f2=importlib.import_module('02_features'); X,S,m=f2.X,f2.S,f2.m
import os; P=f2.OUT+'main_e01.csv'
if os.path.exists(P): R=pd.read_csv(P,index_col=0).rename(columns={'skew':'sk'})   # 画像の読み直しを省く
else:
    R=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f2.OUT+'mir2_*.csv'))]).dropna(subset=['inv']).set_index('i')
    hi=['Bulge','White','CafeWall','Ouchi']; fam=m.fam.reindex(R.index); print(fam.value_counts().to_string())
    rows=[]
    for i in R.index:
        H,W=S[i]; L=f2.lab(np.array(X[i,:H:2,:W:2]))[1].astype(float); L=(L-np.percentile(L,2))/max(1e-6,np.percentile(L,98)-np.percentile(L,2)); L=L.clip(0,1)
        rows.append((abs(((L-L.mean())**3).mean()/L.std()**3),abs(np.mean(L>.5)-.5),abs(L.mean()-.5)))
    R[['sk','bal','mean']]=rows; R['fam']=fam; R['K']=m.K.reindex(R.index) if 'K' in m else np.nan
    R.to_csv(f2.OUT+'main_e01.csv')
n0=len(R); R=R.replace([np.inf,-np.inf],np.nan).dropna(subset=['sk','bal','mean']); print('値が出ない絵を除外',n0-len(R),'/',n0)
from scipy.stats import spearmanr
print('inv と歪度の相関',spearmanr(R.inv,R.sk)[0])
A=np.c_[np.ones(len(R)),R.sk.clip(0,4),R.bal,R['mean'],R.sk.clip(0,4)**2,R.bal**2]; b=np.linalg.lstsq(A,R.inv,rcond=None)[0]; R['res']=R.inv-A@b
print('分散の説明率',1-R.res.var()/R.inv.var()); print(R.groupby('fam')[['inv','res','sk','bal']].agg('mean').join(R.fam.value_counts()).sort_values('inv').round(2).to_string())
def auc(a,b): return (a.values[:,None]>b.values[None]).mean()+.5*(a.values[:,None]==b.values[None]).mean()
g=R.groupby('fam').inv.mean(); g=g[R.fam.value_counts().reindex(g.index)>=25].sort_values(); lo,up=g.index[:5],g.index[-5:]
print('下',list(lo),'上',list(up)); a,c=R[R.fam.isin(up)],R[R.fam.isin(lo)]
print('AUC 生',auc(a.inv,c.inv),'補正後',auc(a.res,c.res))
q=R[(R.bal<.15)&(R.sk<.7)]; a,c=q[q.fam.isin(up)],q[q.fam.isin(lo)]; print('明暗つりあい画像だけ',len(a),len(c),auc(a.inv,c.inv)); print(c.fam.value_counts().to_string())
