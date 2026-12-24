"""Atala-Gérard & Bach (2017) の公開データの再解析。使い方: raw.csv(rawDataAnonymised.xlsx, figshare 3804318 の表1を csv にしたもの)のある場所で実行。
データの利用条件が明記されていないため、データはここに置かない。絵は使っていない。符号の約束は原著の loadAndPlot.R と同じ。"""
import csv,numpy as np,itertools
from collections import defaultdict
D=defaultdict(lambda: defaultdict(list))
for r in csv.DictReader(open('raw.csv')):
    if not r['v_end'] or r['id']=='': continue
    a,b,d,v,i=float(r['grey11']),float(r['grey21']),r['direction'].strip(),float(r['v_end']),int(float(r['id']))
    if a>b: a,b,d=b,a,('r' if d=='l' else 'l')
    D[i][(round(a,3),round(b,3))].append(v if d=='l' else -v)
G=[i for i in D if 10<=i<=20]; rng=np.random.default_rng(1)
m=lambda i,k: np.mean(D[i][k])
def rep(n,x):
    x=np.array(x); b=rng.choice(x,(20000,len(x))).mean(1); print(n,'平均%.2f 95%%[%.2f,%.2f] 正%d/%d'%(x.mean(),*np.percentile(b,[2.5,97.5]),(x>0).sum(),len(x)), np.round(np.sort(x),2))
keys=sorted(D[G[0]]); print(keys)
K=lambda a,b:min(keys,key=lambda k:abs(k[0]-a)+abs(k[1]-b))
for p,q in(((.13,.37),(.63,.87)),((0,.37),(.63,1)),((.13,.62),(.38,.87)),((.26,.37),(.63,.74))):
    p,q=K(*p),K(*q); print(p,q)
    rep('  偶',[(m(i,p)+m(i,q))/2 for i in G]); rep('  奇',[(m(i,p)-m(i,q))/2 for i in G])
for k in((.167,.833),(.333,.667)): rep(str(k),[m(i,K(*k)) for i in G])
# 当てはめ
X=np.array(keys); Y=np.array([np.mean([m(i,k) for i in G]) for k in keys]); SE=np.array([np.std([m(i,k) for i in G],ddof=1)/len(G)**.5 for k in keys])
def odd(X,k,p):
    a,b=X[:,0]**p,X[:,1]**p; h=lambda z:np.tanh(k*z); return h(b)-h(a)+h(1-b)-h(1-a)
def ev(X,p=1): d=X[:,1]**p-X[:,0]**p; return d*(1-d)
W=1/np.maximum(SE,.03)
def fit(X,Y,W,ps,two):
    best=(1e9,)
    for k in np.geomspace(.3,30,40):
        for p in ps:
            B=[odd(X,k,p)]+([ev(X,p)] if two else [])
            B=np.array(B).T; c=np.linalg.lstsq(B*W[:,None],Y*W,rcond=None)[0]; s=(((B@c-Y)*W)**2).sum()
            if s<best[0]: best=(s,k,p,c)
    return best
pr=lambda b,X,two: np.array([odd(X,b[1],b[2])]+([ev(X,b[2])] if two else [])).T@b[3]
P=np.linspace(.3,3,28)
print('観測',np.round(Y,2))
for n,ps,two in(('奇だけ p=1',[1.],0),('奇だけ+べき p',P,0),('偶+奇 p=1',[1.],1),('偶+奇+べき p',P,1)):
    b=fit(X,Y,W,ps,two); L=0
    for j in range(len(Y)):
        q=np.arange(len(Y))!=j; bb=fit(X[q],Y[q],W[q],ps,two); L+=((pr(bb,X[j:j+1],two)[0]-Y[j])*W[j])**2
    # 観察者1(実験1)への当てはめ
    k0=sorted(D[0]); X0=np.array(k0); Y0=np.array([m(0,k) for k in k0]); c=fit(X0,Y0,np.ones(len(Y0)),ps,two)
    print(n,'chi2=%.1f k=%.2f p=%.2f'%b[:3],np.round(b[3],2),'LOO=%.1f'%L,np.round(pr(b,X,two),2),'| 観察者0 SSE=%.2f k=%.2f p=%.2f'%c[:3],np.round(c[3],2))
# 観察者ごとの偶と奇、白黒だけ(鏡映しで同じ = 0 のはず)の統制
rep('統制(0,1)',[m(i,K(0,1)) for i in G]); rep('統制(.5,.5)',[m(i,K(.5,.5)) for i in G])
rep('S - 統制',[(m(i,K(.167,.833))+m(i,K(.333,.667)))/2-m(i,K(0,1)) for i in G])
E_=[(m(i,K(.167,.833))+m(i,K(.333,.667)))/2 for i in G]; O_=[np.mean([(m(i,K(*p))-m(i,K(*q)))/2 for p,q in(((.13,.37),(.63,.87)),((0,.37),(.63,1)))]) for i in G]
print('S の動きと奇の部分の、人の間の相関 r=%.2f (n=11)'%np.corrcoef(E_,O_)[0,1])

# 改訂で追加: 足し算の規則の点検
print('--- 足し算の規則 V4(a,b)=u(a)-u(b) の輪')
rep('(.13,.37)+(.38,.87) - (.13,.62)-(.63,.87)',[m(i,K(.13,.37))+m(i,K(.38,.87))-m(i,K(.13,.62))-m(i,K(.63,.87)) for i in G])
rep('(0,.37)+(.38,.87) - (0,1) +... no: (0,.37)+(.38,.87)-[(0,1)-(.63,1)+(.63,.87)]',[m(i,K(0,.37))+m(i,K(.38,.87))-(m(i,K(0,1))-m(i,K(.63,1))+m(i,K(.63,.87))) for i in G])
# arXiv 2106.09979 の回帰直線(本文の値)。c=0,1 は白黒だけの縞で本当は動かないので、外挿しない範囲も示す
for n,a,b in(("TK",-1.6735,.8816),("TS",-2.3341,1.8321),("EW",-1.1013,.7252)): print(n,'v(.5)=%.3f (v0-v1)/2=%.3f (v(.1)-v(.9))/2=%.3f 逆転%.3f'%(a*.5+b,-a/2,-a*.4,-b/a))
for n,a,b in(("TK4",-1.7498,.3055),("TS4",-2.7080,.2631),("EW4",-2.0145,.5929)): print(n,'ゼロの位置 %.3f(鏡映しなら.301)'%(-b/a))
# 時間で変わる一つの曲線(形は自由、単調)の当てはめ
X=np.array(keys); Y=np.array([np.mean([m(i,k) for i in G]) for k in keys]); W=1/np.maximum(SE,.03)
def mod(q):
    e=lambda x:sum(c*x**(j+1) for j,c in enumerate(q[1:]))
    D=1+e(1.); return q[0]*(np.arctan((X[:,1]+e(X[:,1])-X[:,0]-e(X[:,0]))/D)-np.arctan(X[:,1]-X[:,0]))
rng=np.random.default_rng(0)
for n in(2,3,4):
    best=(1e9,None)
    for s in range(300):
        q=np.r_[rng.choice([.5,2,6]),rng.normal(0,1.5,n)]; lam=1.; R=lambda q:(mod(q)-Y)*W; c=(R(q)**2).sum()
        for _ in range(150):
            J=np.array([(R(q+h)-R(q-h))/2e-5 for h in 1e-5*np.eye(n+1)]).T; st=np.linalg.solve(J.T@J+lam*np.eye(n+1),-J.T@R(q)); cn=(R(q+st)**2).sum()
            if np.isfinite(cn) and cn<c: q,c,lam=q+st,cn,lam*.4
            else: lam*=3
            if lam>1e9: break
        x=np.linspace(0,1,101); fx=x+sum(q[j+1]*x**(j+1) for j in range(n))
        ok=(np.diff(fx)>0).all()
        if ok and c<best[0]: best=(c,q,(np.diff(fx)>0).all())
    print('一つの曲線(時間で変わる)、曲線の自由な数',n,'chi2=%.0f'%best[0],'単調',best[2],np.round(mod(best[1]),2))
