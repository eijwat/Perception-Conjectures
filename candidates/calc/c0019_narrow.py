"""C0019 の狭い版: 1か所の値が何を表すか。人と人の値の相関は、別の場所で測ると 1/(1+R)(R=人×場所の分散/人の分散)。模擬計算。"""
import os; os.environ['OMP_NUM_THREADS']='4'
import numpy as np
rng=np.random.default_rng(19); L=8
print('R -> 真の「1か所の値と別の1か所の値の相関」 / 「1か所と8か所平均の相関」')
for R in(.25,.4,.6,1,1.5,2): print(R,'%.2f / %.2f'%(1/(1+R),(1+R/L)/np.sqrt((1+R)*(1+R/L))))
def rat(y,m=None):
    p1,p2=y[...,0],y[...,1]; a=p1.mean(1,keepdims=True); b=p2.mean(1,keepdims=True)
    return ((p1-a)*(p2-b)).sum(1)/(L-1), a[:,0]*b[:,0]
def run(n,R,h,j=1.,sims=200):
    """h=人×場所の分散のうち感度で説明される割合。感度も2日測る(信頼性0.7)。除くのは場所ごとの共分散による(誤差を補正)"""
    out=[]
    for _ in range(sims):
        s=rng.normal(size=(n,L)); s-=s.mean(1,keepdims=True)
        y=rng.normal(size=(n,1,1))+(np.sqrt(R*h)*s+np.sqrt(R*(1-h))*rng.normal(size=(n,L)))[...,None]+rng.normal(size=(n,L,2))
        x=s[...,None]+rng.normal(0,np.sqrt(.43),(n,L,2)); y=y-y.mean(0); x=x-x.mean(0)
        pl,mm=rat(y); xx,_=rat(x); yc=y-y.mean(1,keepdims=True); xc=x-x.mean(1,keepdims=True)
        xy=((yc[...,0]*xc[...,1]+yc[...,1]*xc[...,0])/2).sum(1)/(L-1)
        ix=np.vstack([np.arange(n),rng.integers(0,n,(300,n))]); P=pl[ix].mean(1);V=np.clip(mm[ix].mean(1)-P/L,1e-3,None);S=P-xy[ix].mean(1)**2/xx[ix].mean(1)
        q=P/V; r=S/V; out.append([q[0],r[0],np.quantile(q[1:],.975)<1,np.quantile(q[1:],.025)>.5,np.quantile(r[1:],.025)>.5,np.quantile(q[1:],.025)>=1])
    return np.array(out,float)
print('n R h | 除く前の比 除いた後の比 | 棄却(前の比の上限<1) 前の比の下限>0.5 後の比の下限>0.5 前の比の下限>=1')
for n in(80,160):
    for R,h in((.4,.5),(.6,.5),(1,0),(1,.5),(1,1),(1.5,.5),(2,.5)):
        o=run(n,R,h); print(n,R,h,'| %.2f %.2f |'%tuple(np.median(o[:,:2],0)),' '.join('%.2f'%x for x in o[:,2:].mean(0)),flush=True)
