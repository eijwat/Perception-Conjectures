import numpy as np
rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];k=np.round(rc[:,1]/13).astype(int);X=[];L=[];F=60
for v,amp,wd,sp,col in (('A新しい縞',.4,1,1,0),('B薄い',.1,1,1,0),('C幅2歩2',.4,2,2,0),('D幅2歩1',.4,2,1,0),('E列ごと反転',.4,1,1,1)):
    for H in (1,2,3,4,6):
        n=F//H+1;t_=np.arange(n);a=(-1)**t_;b=(-1)**(t_//2)
        for sd in range(3):
            g=np.random.default_rng(77000+1000*H+sd);s0=np.repeat(np.repeat([1,-1],24//wd)[g.permutation(48//wd)],wd);sg=g.choice([1,-1],(n,48) if col else (n,1))
            for c,fl in (('なし',np.ones((n,1))),*[('全体',sg*q[:,None]) for q in (a*0+1,a,b,a*b)]):
                fl=np.broadcast_to(fl,(n,48))
                for m in (1,-1): s=np.stack([fl[t][(m*k-sp*t)%48 if 0 else (m*k)%48]*s0[(m*k-sp*t)%48] for t in range(n)]);X.append((.5+amp*s[np.arange(F)//H]).astype('f2'));L.append(f'{v}|{H}|{c}|{sd}|{m}')
np.savez('data/analysis/tiles/rob_stim.npz',X=np.stack(X),label=L);print(len(L))
