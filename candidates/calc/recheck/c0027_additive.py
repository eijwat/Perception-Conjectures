"""C0027 再審査: 「後から加わるものは何もない」模型。錯視ごとの差 e は最初から同じ絶対量であり、共通の利得で錯視の平均だけが 1/G に縮む。
強さ(10ms)=1*(1+F)+e, 強さ(500ms)=(1+F)/G+e。平均で割ると e だけが G 倍に見える。判定は候補の三つの線で行う。人のデータではない。"""
import sys,numpy as np
sys.dont_write_bytecode=True
rng=np.random.default_rng(5)
z=lambda n,v,k=1: rng.normal(0,np.sqrt(v),(n,k))
def data(m,n,k,vF,ve,G,c,vc,ra=.5,rb=.6):
    F=z(n,vF)
    e=z(n,ve,k)
    if m=='const': a=F+e; b=F+G*e
    if m=='late': a=F+e; b=a+z(n,(G*G-1)*ve,k)
    if m=='sens': a=F+e; b=F+G*e
    T=np.sqrt(vc)*(np.sqrt(c)*F/np.sqrt(vF)+z(n,1-c))+z(n,1-vc,3)
    ea=(vF+ve)*(1-ra)/ra; eb=b.var()*(1-rb)/rb
    return a+z(n,ea,k),a+z(n,ea,k),b+z(n,eb,k),b+z(n,eb,k),T+z(n,.4,3),T+z(n,.4,3)
def st(d,w=None):
    n=len(d[0])
    Z=np.hstack(d); k=d[0].shape[1]
    return Z,k
def stats(C,k):
    s=np.cumsum([0,k,k,k,k,3,3]); B=lambda i,j:C[...,s[i]:s[i+1],s[j]:s[j+1]]
    T=lambda M:np.swapaxes(M,-1,-2)
    A=(B(0,1)+T(B(0,1)))/2; D=(B(2,3)+T(B(2,3)))/2; H=(B(0,3)+B(1,2))/2; Q=(B(4,5)+T(B(4,5)))/2; M=(B(0,5)+B(1,4))/2
    o=~np.eye(k,dtype=bool); o3=~np.eye(3,dtype=bool); tr=lambda X:np.trace(X,axis1=-2,axis2=-1)/k
    ca,cq=A[...,o].mean(-1),Q[...,o3].mean(-1)
    K=np.where((ca>0)&(cq>0),M.mean((-1,-2))/np.sqrt(np.abs(ca*cq)),np.nan)
    return np.stack([ca/tr(A),D[...,o].mean(-1)/tr(D),H[...,o].mean(-1)/ca,tr(D)/tr(A),tr(H)/np.sqrt(np.abs(tr(A)*tr(D))),K],-1)
def trial(*p,B=300):
    Z,k=st(data(*p)); n=len(Z); W=rng.multinomial(n,np.ones(n)/n,B)/n
    mu=W@Z; C=np.einsum('bi,ij,ik->bjk',W,Z,Z,optimize=True)-mu[:,:,None]*mu[:,None,:]
    e=stats(np.cov(Z.T),k); b=stats(C,k); lo,hi=np.nanpercentile(b,[2.5,97.5],axis=0); d=e[0]-e[1]; dl,dh=np.percentile(b[:,0]-b[:,1],[2.5,97.5])
    if np.isnan(b[:,5]).mean()>.05: lo[5],hi[5]=-9,9
    rej=dh<.15 or hi[2]<.5 or lo[5]>.5; sup=d>=.15 and dl>0 and lo[2]>.5 and hi[5]<.5
    return e,sup,rej
def go(name,*p,R=150):
    r=[trial(*p) for _ in range(R)]; e=np.nanmedian([x[0] for x in r],0)
    print(f'{name:58s} r10 {e[0]:.2f} r500 {e[1]:.2f} L {e[2]:.2f} V {e[3]:.2f} W {e[4]:.2f} K {e[5]:.2f} | 支持 {np.mean([x[1] for x in r]):.2f} 棄却 {np.mean([x[2] for x in r]):.2f}',flush=True)
# m,n,k,vF,ve,G,c(課題の共通分散のうち F が占める割合),vc(課題の共通分散の割合)
g=2.5
go('対立: 最初から同じ量の個別差+共通の利得(2.5倍)','const',300,4,.5,.5,g,.04,.5)
go('本予想: 後から加わる(同じ分散比)','late',300,4,.5,.5,g,.04,.5)
go('対立 3錯視','const',300,3,.5,.5,g,.04,.5)
go('本予想 3錯視','late',300,3,.5,.5,g,.04,.5)
go('本予想 r10=0.35 4錯視','late',300,4,.35,.65,g,.04,.5)
go('本予想 r10=0.25 3錯視','late',300,3,.25,.75,g,.04,.5)
for vc in(.3,.15,.08): go(f'本予想 課題どうしの真の相関{vc}','late',300,4,.5,.5,g,.04,vc)
for c in(1,.5,.25,.15): go(f'感度の説 課題の共通分散の{c}が感度','sens',300,4,.5,.5,g,c,.5)
