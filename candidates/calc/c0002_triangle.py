"""C0002: how safe is the bound P(A>B)+P(B>C)+P(C>A) <= 2, and how large must a cycle be to pass it? No human data."""
import numpy as np
from scipy.stats import norm
from scipy.optimize import minimize
rng=np.random.default_rng(7); Phi=norm.cdf
# 1) one map per trial, pair-specific noise: the best map maximises Phi(x/s1)+Phi(y/s2)+Phi(-(x+y)/s3); mixtures cannot do better.
def bound(s):
    f=lambda v:-(Phi(v[0]/s[0])+Phi(v[1]/s[1])+Phi(-(v[0]+v[1])/s[2]))
    return max(-minimize(f,x0,method='Nelder-Mead').fun for x0 in((.5,.5),(2,2),(4,4),(3,-6),(-6,3)))
print('largest sum from one (jittering) map when one pair is R times noisier; mean rate needed')
for R in(1,1.2,1.5,2,3,5,10): b=bound((1,1,R)); print(f'R={R}: {b:.3f}  mean {b/3:.3f}')
print('any R: 2.5. key bias / lapses: a guess = "always the left one" is itself a total order, so it stays within 2; a clockwise bias b gives',
      *(f'b={b}: {3*(b+(1-b)*2/3):.2f}' for b in(.05,.1,.2)))
# 2) the attention escape: the pair is known BEFORE viewing and the attended one of a pair, or each pair, gets its own map
print('pair known before viewing: map may differ by pair -> sum up to 3 (no bound).')
# 3) needed cyclic size: map part m (A,B,C), cyclic part c added to each pair (units: SD of one comparison; JND75 = .674 SD)
print('cyclic part needed (in JND75) to reach mean 67% / 72% / 75%:',*(f'{norm.ppf(p)/.6745:.2f}' for p in(2/3,.72,.75)))
for spread in(0,1,2): print(f'map spread +/-{spread} SD: cyclic part needed for sum 2.1 ->',
    '%.2f JND'%(next(c for c in np.arange(0,6,.01) if Phi(spread+c)+Phi(spread+c)+Phi(-2*spread+c)>2.1)/.6745))
# 4) frames version: reading weight differs by pair. value = (1-w)*luminance + w*paper; compare within a frame w0, across w1.
print('two scales with free L and paper: best designs over random scenes; items differ in luminance L and paper R by up to D JND')
for D in(1,2,4,8):
    for dw in(.1,.3,.6):
        w=np.array([.5-dw/2,.5+dw/2]); best=0
        L=rng.uniform(-D/2,D/2,(200000,3)); Rr=rng.uniform(-D/2,D/2,(200000,3)); s=0
        for k,(i,j) in enumerate(((0,1),(1,2),(2,0))):
            ww=w[0] if k==0 else w[1]; s=s+Phi(.6745*((1-ww)*(L[:,i]-L[:,j])+ww*(Rr[:,i]-Rr[:,j])))
        print(f'D={D} JND, weight change {dw}: max sum {s.max():.2f}',end=' | ')
    print()
# 5) power: sum with person SD
for N,n,mean in((40,150,.75),(40,150,.70),(40,150,2/3),(40,150,.5)):
    q=[]
    for _ in range(2000):
        z=rng.normal(norm.ppf(mean)*np.sqrt(1+.3**2),.3,N); p=rng.binomial(3*n,Phi(z))/(3*n); se=p.std(ddof=1)/np.sqrt(N); q.append((3*(p.mean()-2.02*se)>2.1, 3*(p.mean()+2.02*se)<2.1))
    q=np.mean(q,0); print(f'N={N} trials/pair={n} true mean {mean:.2f}: P(lower CI of sum >2.1)={q[0]:.2f}  P(upper <2.1)={q[1]:.2f}')
# 6) shadows/lights: seen difference(i,j) = (Li-Lj) - k_ij*(Ei-Ej), k_ij = share of the light difference that is discounted for that pair.
#    Two light levels: the pair inside one frame has Ei=Ej, both cross pairs share one k -> loop sum is 0 (no cycle possible).
#    Three levels, each step a doubling of light: loop sum = J*(k12+k23-2*k13), J = ln2/Weber fraction (3% guessed).
J=np.log(2)/.03
print(f'one doubling of light = {J:.0f} JND. discount mismatch k12+k23-2*k13 needed for mean 67% / 72% / 75%:',*(f'{3*norm.ppf(p)/.6745/J:.2f}' for p in(2/3,.72,.75)))
# best rival: one map with TWO readings per place (light L, paper R) and an answer rule that mixes them differently by pair -> same formula, k_ij = mixing weight.
