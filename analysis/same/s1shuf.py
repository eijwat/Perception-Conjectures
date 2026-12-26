"""並んだ円盤とでたらめな円盤: 鏡で逆になる成分の大きさと成績。"""
import pandas as pd,numpy as np
from scipy.stats import spearmanr
d=pd.read_csv('data/literature/midd_repo/shuf.csv');d['i']=d.model_id.str[-3:].astype(int)
rng=np.random.default_rng(0)
def rep(x,y,lab):
    g=-np.arange(50);a=spearmanr(g,x)[0];b=spearmanr(g,y)[0]
    bs=[spearmanr(g[k],x[k])[0]-spearmanr(g[k],y[k])[0] for k in rng.integers(0,50,(3000,50))]
    print(lab,'並んだ',round(a,2),'p',round(spearmanr(g,x)[1],4),'| でたらめ',round(b,2),'p',round(spearmanr(g,y)[1],4),'| 差の95%',np.percentile(bs,[2.5,97.5]).round(2),'中央値(並/で)',np.median(x).round(4),np.median(y).round(4))
P=d.pivot(index='i',columns='group')
for g in d.group.unique(): rep(P['canonical_reflection_abs_A'][g].values,P['shuffle_mean_abs_A'][g].values,g)
rep(P['canonical_reflection_abs_A'].mean(axis=1).values,P['shuffle_mean_abs_A'].mean(axis=1).values,'三つの平均')
