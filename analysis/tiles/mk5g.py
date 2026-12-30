"""5ms きざみ。一歩 10,15,20,30,40,60,90,120 ms。1.2秒。作りは mkflip2 と同じ。"""
import numpy as np
rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];k=np.round(rc[:,1]/13).astype(int);X=[];L=[];F=240
for H in (4,8,12,16):
    n=F//H+1;t_=np.arange(n);a=(-1)**t_;b=(-1)**(t_//2)
    for sd in range(8):
        g=np.random.default_rng(9000*H+sd);s0=np.repeat([1,-1],24)[g.permutation(48)];sg=g.choice([1,-1],n)
        for c,fl in (('なし',a*0+1),('全体',sg),('全体',sg*a),('全体',sg*b),('全体',sg*a*b)):
            for m in (1,-1): s=np.stack([fl[t]*s0[(m*k-t)%48] for t in range(n)]);X.append((.5+.4*s[np.arange(F)//H]).astype('f2'));L.append(f'{H}|{c}|{sd}|{m}')
np.savez('data/analysis/tiles/g5_stim.npz',X=np.stack(X),label=L);np.savez('data/analysis/tiles/g20_stim.npz',X=np.stack(X)[:,::4],label=L);print(len(L))
