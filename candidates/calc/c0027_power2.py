"""C0027 直し: W(同じ錯視の10対500msの真の相関)を判定に戻したときの、対立説との分離と人数。模擬計算で、人のデータではない。
単位: 各条件の平均で割った値。W は相関なので割り方によらない。a=1+F+e(10ms)
late: 後から加わる  b=a+c       真の W=sqrt(r500/r10)
const: 何も加わらず共通の利得だけ  b=F+G e
art: 測定の癖(偽の錯視)が各条件の真の分散に占める割合。10msと500msで別の癖とする(対立説に一番有利)
q: 課題の共通分散のうち F の割合, vc: 課題どうしの真の相関"""
import os; os.environ['OMP_NUM_THREADS']='4'
import sys,numpy as np
rng=np.random.default_rng(12); z=lambda n,v,k=1:rng.normal(0,np.sqrt(v),(n,k)); LINE=.7
def data(m,n,k,r10,r500,G,art,q,vc,ra=.5,rb=.6,lam=1.):
    F=z(n,r10); e=z(n,1-r10,k); a=F+e
    if m=='late': b=a+z(n,r10/r500-1,k); vb=r10/r500
    if m=='const': b=F+G*e; vb=r10+(1-r10)*G*G
    if m=='brief': g=np.sqrt(.2)*F/1; b=.2*F+z(n,1-.04*r10,k); vb=1.
    va=1/(1-art); vb2=vb/(1-art); a=a+z(n,va*art,k); b=b+z(n,vb2*art,k)
    T=np.sqrt(vc)*(np.sqrt(q)*F/np.sqrt(r10)+z(n,1-q))+z(n,1-vc,3)
    A,B=va*(1-ra)/ra,vb2*(1-rb)/rb
    return np.hstack([a+z(n,A,k),a+z(n,A,k),b+z(n,B,k),b+z(n,B,k),T+z(n,.4,3),T+z(n,.4,3)])
def stats(C,k):
    s=np.cumsum([0,k,k,k,k,3,3]); B=lambda i,j:C[...,s[i]:s[i+1],s[j]:s[j+1]]; T=lambda M:np.swapaxes(M,-1,-2)
    A=(B(0,1)+T(B(0,1)))/2;D=(B(2,3)+T(B(2,3)))/2;H=(B(0,3)+B(1,2))/2;Q=(B(4,5)+T(B(4,5)))/2;M=(B(0,5)+B(1,4))/2
    o=~np.eye(k,dtype=bool);o3=~np.eye(3,dtype=bool);tr=lambda X:np.trace(X,axis1=-2,axis2=-1)/k
    ca,cq=A[...,o].mean(-1),Q[...,o3].mean(-1)
    K=np.where((ca>0)&(cq>0),M.mean((-1,-2))/np.sqrt(np.abs(ca*cq)),np.nan)
    return np.stack([ca/tr(A)-D[...,o].mean(-1)/tr(D),H[...,o].mean(-1)/ca,tr(H)/np.sqrt(np.abs(tr(A)*tr(D))),K],-1)
def trial(p,B=200):
    Z=data(*p);n,k=len(Z),p[2];w=rng.multinomial(n,np.ones(n)/n,B)/n;mu=w@Z
    C=np.stack([(Z*x[:,None]).T@Z for x in w])-mu[:,:,None]*mu[:,None,:]
    e=stats(np.cov(Z.T),k);b=stats(C,k);lo,hi=np.nanpercentile(b,[2.5,97.5],axis=0)
    if np.isnan(b[:,3]).mean()>.05: lo[3],hi[3]=-9,9
    core=e[0]>=.15 and lo[0]>0 and lo[1]>.5 and hi[2]<LINE
    rej=hi[0]<.15 or hi[1]<.5 or lo[2]>LINE or lo[3]>.5
    return *e,core and hi[3]<.5,core,rej
def go(name,m,n,k=4,r10=.5,r500=.1,G=2.5,art=0.,q=.04,vc=.5,ra=.5,rb=.6,R=100):
    x=np.array([trial((m,n,k,r10,r500,G,art,q,vc,ra,rb)) for _ in range(R)],float);e=np.nanmedian(x[:,:4],0)
    print(f'{name:44s} n{n} D{e[0]:.2f} L{e[1]:.2f} W{e[2]:.2f}[{np.percentile(x[:,2],2.5):.2f},{np.percentile(x[:,2],97.5):.2f}] K{e[3]:.2f} | 支持{x[:,4].mean():.2f} (Kを除く{x[:,5].mean():.2f}) 棄却{x[:,6].mean():.2f}',flush=True)
print('真の W(const): 行 r10=.3,.5,.7 / 列 G=1.5,2.5,4。癖が両条件に10%,20%なら0.9倍,0.8倍')
for r in(.3,.5,.7): print(r,[round((r+(1-r)*G)/np.sqrt(r+(1-r)*G*G),2) for G in(1.5,2.5,4)])
print('真の W(late)=sqrt(r500/r10):',{(a,b):round(np.sqrt(b/a),2) for a in(.25,.35,.5) for b in(.05,.1,.14)})
go('対立 利得だけ','const',300); go('対立 利得だけ 癖10%','const',300,art=.1); go('対立 利得だけ 癖20%','const',300,art=.2)
go('対立 利得だけ G4 r10.7 癖20%(最悪)','const',300,r10=.7,G=4,art=.2); go('対立 利得だけ 信頼性.35/.4 癖10%','const',300,art=.1,ra=.35,rb=.4)
go('対立 短い光だけ','brief',300)
for n in(300,500): go('本予想','late',n)
go('本予想 癖10%','late',300,art=.1); go('本予想 信頼性.35/.4','late',300,ra=.35,rb=.4); go('本予想 信頼性.35/.4','late',600,ra=.35,rb=.4)
for n in(300,600): go('本予想 r10=.35','late',n,r10=.35)
for n in(300,600): go('本予想 3錯視','late',n,k=3)
for n in(300,1000): go('本予想 r10=.25 r500=.05 3錯視','late',n,k=3,r10=.25,r500=.05)
for n in(300,600): go('本予想 課題の相関.15','late',n,vc=.15)
go('感度の説(+後から加わる) 課題の共通分散の半分','late',300,q=.5); go('感度の説 四分の一','late',300,q=.25); go('感度の説 0.15','late',300,q=.15)
