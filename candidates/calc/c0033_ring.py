"""C0033: does the pair-to-triple rule hold for several kinds of locally coupled bistable units?
p2: P(same) for an isolated pair. p3: P(A,B same) when a third unit is coupled to both.
Ising rule: r=p2/(1-p2); Pall=r^2/(r^2+3); p3=(1+2*Pall)/3.  Common-cause rule: p3=p2.
lam=(p3-p2)/(p3_ising-p2): 1=pairwise, 0=common cause.
No perceptual data are used. This only checks how robust the prediction is to the model's form."""
import numpy as np
rng=np.random.default_rng(1)
def ising(p):
    r=p/(1-p); P=r*r/(r*r+3); return (1+2*P)/3
def run(kind,n,g,reps=1500,T=120.,dt=.02):
    s=rng.choice([-1.,1.],(reps,n)); x=s.copy(); a=np.zeros((reps,n)); k=np.zeros((reps,n))
    same=0.;c=0; nsw=0
    for i in range(int(T/dt)):
        S=s.sum(1,keepdims=True)-s           # state of the others
        if kind=='well':                      # noisy double well, coupling through state
            inp=g*S
        elif kind=='adapt':                   # double well with slow adaptation
            inp=g*S-a; a+=dt/4.*(.35*s-a)
        elif kind=='sat':                     # coupling saturates over neighbours
            inp=g*np.tanh(S*1.0)/np.tanh(1.0)
        elif kind=='avg':                     # coupling normalised by number of neighbours
            inp=g*S/(n-1)
        elif kind=='change':                  # coupling only by transient after a switch (250 ms)
            K=k.sum(1,keepdims=True)-k; inp=g*K
        x+=dt*(4*(x-x**3)+4*inp)+np.sqrt(dt)*1.55*rng.standard_normal(x.shape)
        ns=np.where(x>.4,1.,np.where(x<-.4,-1.,s))
        sw=ns!=s; k*=np.exp(-dt/.25); k[sw]=ns[sw]; nsw+=sw.sum(); s=ns
        if i*dt>20:
            same+=(s[:,0]==s[:,1]).mean(); c+=1
    return same/c, nsw/(reps*n*T)
print('kind g p2 p3 p3_ising lam switches/s')
for kind,gs in dict(well=(.05,.1,.2),adapt=(.05,.1,.2),sat=(.05,.1,.2),avg=(.05,.1,.2),change=(.5,1.,2.)).items():
    for g in gs:
        p2,r2=run(kind,2,g); p3,_=run(kind,3,g); q=ising(p2)
        print(kind,g,f'{p2:.3f} {p3:.3f} {q:.3f} {(p3-p2)/(q-p2):.2f} {r2:.2f}',flush=True)
