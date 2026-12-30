"""動くランダム縞。一歩ごとの白黒反転: なし / 毎回 / でたらめ(全体いっしょ) / でたらめ(列ごと別々=対照)。左右の組。"""
import numpy as np
rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];k=np.round(rc[:,1]/13).astype(int);X=[];L=[];F=60
for H in (1,2,3,4,6,10):
    for c in ('なし','毎回','全体','列別'):
        for sd in range(8):
            g=np.random.default_rng(1000*H+sd);n=F//H+1;s0=np.repeat([1,-1],24)[g.permutation(48)]
            fl=np.ones((n,48));
            if c=='毎回': fl=((-1.)**np.arange(n))[:,None]*fl
            if c=='全体': fl=g.permutation(np.resize([1,-1],n))[:,None]*fl
            if c=='列別': fl=g.choice([1,-1],(n,48))
            for m in (1,-1):
                s=np.stack([fl[t][(m*k)%48]*s0[(m*k-t)%48] for t in range(n)]);X.append((.5+.4*s[np.arange(F)//H]).astype('f2'));L.append(f'{H}|{c}|{sd}|{m}')
np.savez('data/analysis/tiles/flip_stim.npz',X=np.stack(X),label=L);print(len(L))
