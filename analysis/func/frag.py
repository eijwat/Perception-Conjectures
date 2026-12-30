"""でたらめな円盤の中の「蛇のかけら」を数え、網の答えと比べる。
k = (0→C→255 の向きの隣り合い) − (逆向き)。3段の輪では3種類のさかい目の差し引きが必ず同じ数になるので、一つの数で足りる。"""
import numpy as np
from scipy.stats import spearmanr,pearsonr
g=np.random.default_rng(20261228);P=[np.arange(72)]+[g.permutation(72) for _ in range(30)];q=[np.tile([0,1,2],24)[p] for p in P]
d=np.array([[(np.roll(s,-1)-s)%3 for s in q]])[0];up=(d==1).sum(1);dn=(d==2).sum(1);k=up-dn
print('蛇のかけら(順+逆)の数 蛇',up[0]+dn[0],'でたらめ',np.quantile(up[1:]+dn[1:],[0,.5,1]),'差し引き k 蛇',k[0],'でたらめ',np.sort(k[1:]))
ids=list(range(24,40))+list(range(64,88));Z=[np.load(f'data/analysis/same_new/S{i:04d}.npz') for i in ids];A=np.stack([z['A'] for z in Z]).astype(float)
for lab,v in (('A48',A[:,:,0]),('A207',A[:,:,1]),('W',(A[:,:,1]-A[:,:,0])/2)):
    m=v.mean(0);print(lab,'蛇',m[0].round(4),'でたらめの|平均| 中央',np.median(abs(m[1:])).round(4),'k との相関(30枚)',np.round(pearsonr(k[1:],m[1:]),3),'網ごとの相関の中央',np.median([pearsonr(k[1:],x[1:])[0] for x in v]).round(2),'k あたりの傾き×72 の予測',(np.polyfit(k[1:],m[1:],1)[0]*72).round(4))
