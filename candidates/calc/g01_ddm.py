"""G01: 拡散モデル(DDM)の模擬。速さ別のつり合う差 b/a(実データと同じく d×s の条件の中で反応時間の順位をつける)。
x=物理の差(正答の向き)、s=-1..1(+ = 妨害)。漂流 = 8x - c(t)s。値は例。"""
import numpy as np
from scipy.optimize import minimize
from scipy.special import ndtr

def sim(name,z=0.,b=2.,sb=0.,sa=0.,delay=0.,early=0.,sz=0.,bound=1.,collapse=0.,n=900,dt=.004,seed=0):
    r=np.random.default_rng(seed); X,S=np.meshgrid(np.linspace(.04,.6,7),np.linspace(-1,1,9)); X=np.repeat(X.ravel(),n); S=np.repeat(S.ravel(),n); m=len(X)
    B=b+sb*r.normal(size=m); A=8*np.exp(sa*r.normal(size=m)); y=-z*S+sz*(r.random(m)-.5); rt=np.full(m,np.nan); ok=np.zeros(m); live=np.arange(m)
    for i in range(900):
        t=i*dt; c=np.where(t>=delay,B[live],early); y[live]+=(A[live]*X[live]-c*S[live])*dt+np.sqrt(dt)*r.normal(size=len(live)); h=max(bound-collapse*t,.1)
        hit=np.abs(y[live])>=h; j=live[hit]; rt[j]=t; ok[j]=y[j]>0; live=live[~hit]
        if not len(live): break
    rt[live]=900*dt; ok[live]=y[live]>0; rt=rt+.3+.03*r.normal(size=m)
    k=(X*1000).round()*100+(S*10).round(); o=[]
    from scipy.stats import rankdata
    q=np.empty(m)
    for u in np.unique(k): w=k==u; q[w]=rankdata(rt[w],'ordinal')/w.sum()
    for a_,b_ in((0,.05),(.05,.2),(.2,.4),(.4,.6),(.6,.8),(.8,1)):
        w=(q>a_)&(q<=b_); f=lambda p:-(np.log(np.clip(np.where(ok[w]>0,1,0)*(P:=.02+.96*ndtr(np.exp(p[0])*X[w]-p[1]*S[w]))+(1-ok[w])*(1-P),1e-6,1))).sum(); p=minimize(f,[1.,.5],method='L-BFGS-B').x; o.append(p[1]/np.exp(p[0]))
    return f'{name:44s}{np.round(o,2)}'
C=[('一定(基準)',{}),('出発点が錯視の向き z=.3',dict(z=.3)),('出発点のばらつき大',dict(sz=1.2)),('錯視の強さが試行でばらつく',dict(sb=2.)),('物理の感度が試行でばらつく',dict(sa=.6)),('境界が狭まる',dict(collapse=.6)),
   ('錯視の信号が遅れる .15秒',dict(delay=.15)),('遅れ+出発点のばらつき',dict(delay=.15,sz=1.)),('遅れ+錯視のばらつき',dict(delay=.15,sb=2.)),('はじめ逆向き -4、.15秒後に +2',dict(delay=.15,early=-4.)),('出発点が逆向き z=-.2',dict(z=-.2)),('出発点が逆向き+感度のばらつき',dict(z=-.2,sa=.6,sb=2.))]
if __name__=='__main__':
    print('速い5% / 5-20 / 20-40 / 40-60 / 60-80 / 80-100%   (一定なら .25)')
    print('\n'.join(sim(n,**k) for n,k in C))
