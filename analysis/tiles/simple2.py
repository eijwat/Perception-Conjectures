import sys;sys.path.insert(0,'analysis/tiles')
import numpy as np,io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from simple import model
def st(H,kind,sd,F=240,dt=5):
    hold=H*20//dt;n=F//hold+1;g=np.random.default_rng(1000*H+sd);s0=np.repeat([1,-1],24)[g.permutation(48)];sg=g.choice([1,-1],n);t=np.arange(n);a=(-1)**t;b=(-1)**(t//2);fl={'なし':a*0+1,'毎回':a,0:sg,1:sg*a,2:sg*b,3:sg*a*b}[kind]
    return np.stack([fl[i]*s0[(np.arange(48)-i)%48] for i in range(n)])[np.arange(F)//hold].astype(float)
for name in ('HRC','明暗HRC','三腕'):
    for tau in (20,50,150):
        G={}
        for H in (1,2,3,4,6): G[H]=[np.mean([model(st(H,c,s),name,tau) for s in range(4)]) for c in ('なし','毎回')]+[np.mean([model(st(H,c,s),name,tau) for s in range(4) for c in range(4)])]
        b=max(abs(v[0]) for v in G.values());print(name,f'τ{tau}',' | '.join(f'{H*20}ms '+' '.join(f'{x/b:+.3f}' for x in v) for H,v in G.items()))
