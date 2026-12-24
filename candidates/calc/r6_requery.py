"""Round 6 scouting (not submitted): a target stays in view; a cue at t=0 says which target to judge. When must a surround be present to tilt it?
Weight w(s) of surround shown at s (ms from cue). D=near/far. No human data.
Passive: any causal kernel K_D, r(t)=int K_D(t-s)x(s)ds, read out with g(t) after the cue -> w(s)=int g(t)K_D(t-s)dt.
Best passive versions get a readout of any onset/length, a gain that switches on at the cue, and slow far integration.
Requery: the cue launches a request; it is at the surround at t0+d(D), and the reply is read later."""
import numpy as np
rng=np.random.default_rng(6); s=np.arange(-400,401,2.); u=np.arange(0,1201,2.)
def peak_centroid(w):
    w=np.clip(w,0,None); w=w/w.sum(); return s[np.argmax(w)],(w*s).sum()
def Kern(delay,tau,rise=10.):
    x=u-delay; k=np.where(x>0,(1-np.exp(-x/rise))*np.exp(-np.clip(x,0,None)/tau),0); return k/k.sum()
def passive(D,speed,tau_far=1.,g0=0.,W=333.,ramp=0.,gate=None,tau_near=30.):
    d={'near':20/speed*10,'far':20/speed*10*2.2}[D]           # ms; speed scales delay
    K=Kern(d,tau_near*(tau_far if D=='far' else 1))
    t=np.arange(-400,1201,2.); g=((t>=g0)&(t<g0+W))*np.exp(-np.clip(t-g0,0,None)/150.)
    if ramp: g=g*(1-np.exp(-np.clip(t-g0,0,None)/ramp))
    w=np.array([np.interp(x+u,t,g)@K for x in s])
    if gate is not None: w=w*(1/(1+np.exp(-(s-gate)/15)))      # surround input gain rises at 'gate' after the cue
    return w
def requery(D,t0=60.):
    d,sd={'near':(25,50),'far':(50,65)}[D]; return np.exp(-(s-t0-d)**2/2/sd**2)
M={'passive, slow lateral wires':lambda D:passive(D,3.),'passive, fast wires':lambda D:passive(D,50.),
 'passive, far integrates 4x longer':lambda D:passive(D,10.,tau_far=4),'passive, readout starts +100 and ramps':lambda D:passive(D,5.,g0=100,ramp=60),
 'passive + attention gain at cue(+80)':lambda D:passive(D,5.,g0=50,gate=80),
 'passive + gain + slow far':lambda D:passive(D,5.,g0=50,gate=80,tau_far=4),
 'requery at the cue (conjecture)':requery}
print('model | near peak centroid | far peak centroid | far-near centroid (ms)')
for n,f in M.items():
    a=peak_centroid(f('near')); b=peak_centroid(f('far')); print(f'{n:38s}| {a[0]:+.0f} {a[1]:+.0f} | {b[0]:+.0f} {b[1]:+.0f} | {b[1]-a[1]:+.0f}')
# power: 100-ms surround pulses, centres -200..+300 step 50, sign +/-; shift A deg in total weight; one 2AFC-like report noise 2.5 deg
cent=np.arange(-200,301,50.)
def pulse(f,D,shift=0):
    w=f(D); w=w/w.sum(); return np.array([w[(s-shift>=c-50)&(s-shift<c+50)].sum() for c in cent])
def fitmu(y,X=np.arange(-150,251,5.),S=(40,55,70,90,120)):
    best=None
    for sd in S:
        T=np.exp(-(cent[None]-X[:,None])**2/2/sd**2); a=np.clip((T*y).sum(1)/(T**2).sum(1),0,None); r=((y-a[:,None]*T)**2).sum(1)
        i=r.argmin()
        if best is None or r[i]<best[0]: best=(r[i],X[i])
    return best[1]
def power(f,N,n,A=(1.5,1.0),noise=2.5,B=300,sdp=15.):
    P={d:[pulse(f,d,q) for q in(-30,-20,-10,0,10,20,30)] for d in('near','far')}
    o=[]
    for _ in range(B):
        # group-average curves; person-to-person timing jitter enters as shifts; SE by leave-one-out
        Y={}
        for d,a in zip(('near','far'),A):
            idx=np.clip(np.round(rng.normal(0,sdp,N)/10)+3,0,6).astype(int)
            Y[d]=np.array([a*P[d][i] for i in idx])+noise/np.sqrt(n)*rng.standard_normal((N,len(cent)))
        full=fitmu(Y['far'].mean(0))-fitmu(Y['near'].mean(0))
        jk=np.array([fitmu(np.delete(Y['far'],i,0).mean(0))-fitmu(np.delete(Y['near'],i,0).mean(0)) for i in range(N)])
        se=np.sqrt((N-1)/N*((jk-jk.mean())**2).sum()); o.append((full,full-2.07*se,full+2.07*se))
    o=np.array(o); return o[:,0].mean(),o[:,0].std(),(o[:,1]>0).mean(),(o[:,2]<20).mean()
print('power: mean sd P(CI>0) P(CI upper<20)')
for N,n in((24,300),(24,600)):
    for k in('requery at the cue (conjecture)','passive, fast wires','passive + gain + slow far'):
        print(N,n,'trials/pulse/distance',k,*('%.2f'%v for v in power(M[k],N,n)),flush=True)
