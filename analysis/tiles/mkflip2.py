"""反転の並びを4枚組(σ, σ×交互, σ×2つおき, σ×両方)にする。組の平均では、ずれ1・2・3歩の二点の相関が、どの瞬間でもちょうどゼロ。"""
import numpy as np
rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];k=np.round(rc[:,1]/13).astype(int);X=[];L=[];F=60
for H in (1,2,3,4,6):
    n=F//H+1;t_=np.arange(n);a=(-1)**t_;b=(-1)**(t_//2)
    for sd in range(4):
        g=np.random.default_rng(1000*H+sd);s0=np.repeat([1,-1],24)[g.permutation(48)];sg=g.choice([1,-1],n)
        for c,fl in (('なし',a*0+1),('毎回',a),('全体',sg),('全体',sg*a),('全体',sg*b),('全体',sg*a*b)):
            for m in (1,-1): s=np.stack([fl[t]*s0[(m*k-t)%48] for t in range(n)]);X.append((.5+.4*s[np.arange(F)//H]).astype('f2'));L.append(f'{H}|{c}|{sd}|{m}')
np.savez('data/analysis/tiles/flip2_stim.npz',X=np.stack(X),label=L);print(len(L))
