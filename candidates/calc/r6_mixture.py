"""Round 6 scouting: does "all at once at a random moment" separate from the best graded rivals?
Percept v in [0,1] (0=no layers,1=full illusion). Each model is taken at the time when mean v = .5.
Report noise sd s (in units of the full illusion). mid = share of reports in .3-.7. No human data."""
import numpy as np
from math import log
rng=np.random.default_rng(5); N=400000
def at_half(f):
    ts=np.geomspace(.02,50,60); m=[f(t).mean() for t in ts]; return f(ts[int(np.argmin(abs(np.array(m)-.5)))])
def jump(t): return (rng.exponential(1,N)<t)*1.
def growth(cv):
    sg=np.sqrt(log(1+cv**2)); return lambda t:1-np.exp(-t*np.exp(rng.normal(0,sg,N)))
def bayes(L,dp=1.):  # noisy evidence for layers, posterior-weighted average of two readings; drift dp^2/2, var dp^2 per unit time
    return lambda t:1/(1+np.exp(L-dp**2/2*t-dp*np.sqrt(t)*rng.standard_normal(N)))
def two_criteria(t): return (rng.random(N)<.5)*1.
def slips(t): return np.where(rng.random(N)<.4,0,1-np.exp(-t))  # attention fails on 40% of looks
M={'jump (conjecture)':jump,'graded, fixed rate':growth(.01),'graded, rate cv .5':growth(.5),'graded, rate cv 1.5':growth(1.5),
   'Bayes average, prior logodds -2':bayes(2),'Bayes average, prior logodds -4':bayes(4),'two answer criteria':two_criteria,'graded + 40% attention slips':slips}
print('model | mean sd mid(s=.1) mid(s=.2)')
for n,f in M.items():
    v=at_half(f); print(f'{n:34s}| {v.mean():.2f} {v.std():.2f} '+' '.join('%.2f'%((abs(v+s*rng.standard_normal(N)-.5)<.2).mean()) for s in(.1,.2)))
