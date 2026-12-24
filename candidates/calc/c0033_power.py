"""C0033: power of the planned test. Assumed (guessed) values: 24 people, 300 triple trials and 600 pair trials each,
p2 ~ .75 (SD .06 between people), person-by-condition SD of .04 in p3. All guesses, no human data used."""
import numpy as np
rng=np.random.default_rng(2)
def ising(p):
    r=p/(1-p); P=r*r/(r*r+3); return (1+2*P)/3
def sim(lam,N=24,n2=600,n3=300,B=2000,extra=.04):
    out=[]
    for _ in range(B):
        p=np.clip(rng.normal(.75,.06,N),.6,.9)
        p3=np.clip(p+lam*(ising(p)-p)+rng.normal(0,extra,N),.34,.98)
        a=rng.binomial(n2,p)/n2
        P=(3*p3-1)/2; b=(1+2*rng.binomial(n3,P)/n3)/3
        d=b-a; g=ising(a)-a
        est=d.sum()/g.sum(); res=d-est*g
        se=np.sqrt((res**2).sum()*N/(N-1))/g.sum()
        out.append((est,se))
    o=np.array(out); lo=o[:,0]-2.07*o[:,1]; hi=o[:,0]+2.07*o[:,1]
    return o[:,0].mean(),o[:,0].std(),(hi<.5).mean(),((lo>.5)&(hi<2)).mean(),(lo>2).mean()
print('true_lam mean sd P(hi<.5) P(.5<CI<2) P(lo>2)')
for l in (-1,0,1,1.3,2.5): print(l,*('%.2f'%v for v in sim(l)))
for p in (.7,.75,.8):
    r=p/(1-p);P=r*r/(r*r+3)
    q=r/(r+3) # coupling halved (normalised by number of neighbours)
    print(p,'Pall: pairwise %.3f common %.3f normalised %.3f independent .25 | pair-in-triple %.3f %.3f %.3f'%(P,(3*p-1)/2,q,(1+2*P)/3,p,(1+2*q)/3))
