"""固定した計画2〜4の判定。"""
import numpy as np
from scipy.stats import spearmanr as S
ids=list(range(4,24))+list(range(44,64));d=[np.load(f'data/analysis/same_new/S{i:04d}.npz') for i in ids]
A=np.stack([x['A'] for x in d]).astype(float);L=np.array([float(x['loss']) for x in d]);W=(A[:,:,1]-A[:,:,0])/2
a=W[:,0];s=np.abs(W[:,1:]).mean(1);print('公開000',np.load('data/analysis/same_new/S_pub000.npy')[0])
rng=np.random.default_rng(0);B=rng.integers(0,40,(10000,40));ci=lambda f:np.nanpercentile([f(b) for b in B],[2.5,97.5]).round(2)
print('計画2 誤差とW',S(L,a),ci(lambda b:S(L[b],a[b])[0]))
o=np.argsort(L);print('計画3 よい20個',S(L[o[:20]],a[o[:20]]),'参考 悪い20個',S(L[o[20:]],a[o[20:]]))
f=lambda x,y:(lambda b:S(L[b],x[b])[0]-S(L[b],y[b])[0])
print('計画4 |W|',S(L,abs(a)),'でたらめ',S(L,s),'差の幅',ci(f(abs(a),s)),'参考 向きつきWとの差',ci(f(a,s)))
print('W 正の数',(a>0).sum(),'中央値',np.median(a),'|W|',np.median(abs(a)),'でたらめ',np.median(s))
print('A48<0',(A[:,0,0]<0).sum(),'A207>0',(A[:,0,1]>0).sum(),'参考 -A48',S(L,-A[:,0,0]),'A207',S(L,A[:,0,1]))
print('機械ごと',S(L[:20],a[:20]),S(L[20:],a[20:]))
for k in o: print(ids[k],L[k].round(1),(A[k,0]*1000).round(1),(a[k]*1000).round(1),(s[k]*1000).round(1))
