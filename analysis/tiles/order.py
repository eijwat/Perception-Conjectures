"""24網の平均の答えを、点どうしの積(2,3,4点)で説明する。左右の差だけを使う。"""
import sys;sys.path.insert(0,'analysis/tiles')
from look import *
from itertools import combinations
c=chir&(np.arange(len(rep))<mir);s=2*R.astype(int)-1;m=Q.mean(0)
def feats(k):
    F={}
    for comb in combinations(range(16),k):
        if comb[0]!=0 : continue
        p=[(a//4,a%4) for a in comb]
        cn=lambda pp:min(tuple(sorted(((t+i)%4,(x+j)%4) for t,x in pp)) for i in range(4) for j in range(4))
        a=cn(p);b=cn([(t,-x%4) for t,x in p])
        if a==b or min(a,b) in F: continue
        q=min(a,b);r=max(a,b);f=lambda pp:sum(np.prod([np.roll(s,(-i,-j),(1,2))[:,t,x] for t,x in pp],0) for i in range(4) for j in range(4))
        F[q]=(f(q)-f(r))/16
    return F
X=[];rng=np.random.default_rng(0);fold=rng.integers(0,10,c.sum());tot=[]
for k in (2,3,4):
    F=feats(k);X.append(np.stack(list(F.values()),1)[c]);A=np.concatenate(X,1);y=m[c];pr=np.zeros_like(y)
    for f in range(10):
        a=A[fold!=f];pr[fold==f]=A[fold==f]@np.linalg.solve(a.T@a+3*np.eye(a.shape[1]),a.T@y[fold!=f])
    zz=zero[c];print(k,'点まで 項',A.shape[1],'当てる割合 全部',(1-((y-pr)**2).sum()/(y**2).sum()).round(3),'ゼロ組',(1-((y-pr)[zz]**2).sum()/(y[zz]**2).sum()).round(3))
    w_=np.linalg.solve(A.T@A+3*np.eye(A.shape[1]),A.T@y)[-len(F):];ks=list(F)
    for i in np.argsort(-abs(w_))[:8]: print('    ',f'{w_[i]:+.4f}','点(時,横):',ks[i])
