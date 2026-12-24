"""Scouting: A-B-C in a row. Does the A-C correlation separate neighbour-only links from a scene-level state?
Best versions of each side are built. No perceptual data. Correlations of reported (+/-1) states.
free: B ambiguous; rAC|B = partial correlation given the reported B.  fixed: B pushed by a cue h.
noB: A and C alone (the 'too far to couple' check)."""
import numpy as np
rng=np.random.default_rng(3)
def sim(link,g,h=0.,useB=True,gB=None,reps=1500,T=120.,dt=.02,tauG=None,shared=0.,adapt=0.,recruit=False):
    # units 0=A 1=B 2=C 3=scene state
    W=np.zeros((4,4))
    if link in('near','change'): W[0,1]=W[1,0]=W[1,2]=W[2,1]=g
    if link=='scene':
        gb=g if gB is None else gB
        for i,w in((0,g),(1,gb),(2,g)): W[i,3]=W[3,i]=w
        if recruit and not useB: W[:]=0      # the state exists only when the row is grouped by B
    if not useB: W[1,:]=0; W[:,1]=0
    s=rng.choice([-1.,1.],(reps,4)); x=s.copy(); k=np.zeros_like(s); a=np.zeros_like(s); d=np.zeros((reps,1))
    H=np.zeros(4); H[1]=h
    S=[]
    for i in range(int(T/dt)):
        src=k if link=='change' else s
        d+=dt*(-d/20)+np.sqrt(2*dt/20)*shared*rng.standard_normal(d.shape)
        inp=src@W+H-a; inp[:,[0,2]]+=d; a+=dt/4*(adapt*s-a)
        x+=dt*(4*(x-x**3)+4*inp)+np.sqrt(dt)*1.55*rng.standard_normal(x.shape)
        n=np.where(x>.4,1.,np.where(x<-.4,-1.,s)); sw=n!=s; k*=np.exp(-dt/.25); k[sw]=n[sw]; s=n
        if i*dt>20 and i%25==0: S.append(s.copy())
    Z=np.array(S).reshape(-1,4); c=np.corrcoef(Z[:,:3].T+1e-9*rng.standard_normal((3,len(Z))))
    ab,ac,bc=c[0,1],c[0,2],c[1,2]; par=(ac-ab*bc)/np.sqrt((1-ab**2)*(1-bc**2))
    return ab,ac,par,(Z[:,1]>0).mean()
M={'near state':dict(link='near',g=.2),'near adapt':dict(link='near',g=.2,adapt=.35),'near switch-only':dict(link='change',g=2.),
   'near + shared drift .1':dict(link='near',g=.2,shared=.1),
   'scene equal links':dict(link='scene',g=.3),'scene strong B link':dict(link='scene',g=.3,gB=.8),
   'scene recruited by B':dict(link='scene',g=.3,recruit=True)}
print('model | free rAB rAC rAC|B | rAC with B cued: weak(.1) mid(.3) strong(.8) [P(B=cue)] | rAC no B')
for n,m in M.items():
    f=sim(**m); o=[sim(h=h,**m) for h in(.1,.3,.8)]; z=sim(useB=False,**m)
    print(f'{n:24s}| {f[0]:.2f} {f[1]:.2f} {f[2]:+.2f} | '+' '.join(f'{q[1]:+.2f}[{q[3]:.2f}]' for q in o)+f' | {z[1]:+.2f}',flush=True)
