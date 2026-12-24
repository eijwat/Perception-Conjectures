"""C0027 三度目の審査。まだ試していない二つの単純な説を、候補の判定線(D>=0.15, W<0.7, L>0.5, K<0.5)に当てる。人のデータではない。
gain: 新しい成分は何も加わらない。一つの仕組みの利得の下がり方が、人と錯視ごとに違うだけ(時定数または残る割合の差)。500ms=10ms*残る割合(平均1/2.5)*(1+h_ij)
resp: 見えには共通の個人差がない。人ごとの「周りと反対に答える」傾き beta_i が、あいまいさ(弁別の幅)に比例して全部の課題に乗る。周りのない統制課題や偽の錯視には出ない。
strength=見え s_ij(時間ごとに一部入れ替わる)+beta_i*J(時間)。
使い方: python -I c0027_gain_and_response.py"""
import os; os.environ['OMP_NUM_THREADS']='2'
import numpy as np
rng=np.random.default_rng(3); z=lambda n,v,k=1:rng.normal(0,np.sqrt(v),(n,k))
def data(m,n,k,p,ra=.5,rb=.6):
    if m=='gain':
        cv,r10,ch=p; F=z(n,cv*cv*r10); e=z(n,cv*cv*(1-r10),k); a=1+F+e
        h=np.exp(z(n,np.log(1+ch*ch),k)); b=a*h/h.mean()
    if m=='tau':                     # 強さ(t)=C+(1-C)exp(-t/tau), 提示の間の平均ではなく終わりの値。C(残る割合)と tau が人×錯視で違う
        cv,r10,ch=p; F=z(n,cv*cv*r10); e=z(n,cv*cv*(1-r10),k); s=1+F+e
        C=.35*np.exp(z(n,ch*ch,k)); tau=60*np.exp(z(n,ch*ch,k)); a=s*(C+(1-C)*np.exp(-10/tau)); b=s*(C+(1-C)*np.exp(-500/tau))
    if m=='resp':
        sb,s1,keep,J=p; B=z(n,sb*sb); s=z(n,s1*s1,k); a=1+B+s
        new=z(n,1,k)*s1; b=.4+J*B+.4*(keep*s+np.sqrt(1-keep**2)*new)*2.   # 見えの差は平均の割に2倍(平均が縮むため)
    a=a/a.mean(0);b=b/b.mean(0)
    A=a.var(0).mean()*(1-ra)/ra;D=b.var(0).mean()*(1-rb)/rb
    G=z(n,.5)   # 統制課題は錯視と無関係
    T=G+z(n,.5,3)
    return np.hstack([a+z(n,A,k),a+z(n,A,k),b+z(n,D,k),b+z(n,D,k),T+z(n,.4,3),T+z(n,.4,3)])
def stats(C,k):
    s=np.cumsum([0,k,k,k,k,3,3]);B=lambda i,j:C[...,s[i]:s[i+1],s[j]:s[j+1]];T=lambda M:np.swapaxes(M,-1,-2)
    A=(B(0,1)+T(B(0,1)))/2;D=(B(2,3)+T(B(2,3)))/2;H=(B(0,3)+B(1,2))/2;Q=(B(4,5)+T(B(4,5)))/2;M=(B(0,5)+B(1,4))/2
    o=~np.eye(k,dtype=bool);o3=~np.eye(3,dtype=bool);tr=lambda X:np.trace(X,axis1=-2,axis2=-1)/k
    ca,cq=A[...,o].mean(-1),Q[...,o3].mean(-1);K=np.where((ca>0)&(cq>0),M.mean((-1,-2))/np.sqrt(np.abs(ca*cq)),np.nan)
    r1,r5=ca/tr(A),D[...,o].mean(-1)/tr(D)
    return np.stack([r1-r5,H[...,o].mean(-1)/ca,tr(H)/np.sqrt(np.abs(tr(A)*tr(D))),K,r1,r5],-1)
def go(name,m,p,n=600,k=4,R=60):
    x=[]
    for _ in range(R):
        Z=data(m,n,k,p);w=rng.multinomial(n,np.ones(n)/n,200)/n;mu=w@Z
        C=np.stack([(Z*q[:,None]).T@Z for q in w])-mu[:,:,None]*mu[:,None,:]
        e=stats(np.cov(Z.T),k);lo,hi=np.nanpercentile(stats(C,k),[2.5,97.5],axis=0)
        x.append([*e,e[0]>=.15 and lo[0]>0 and lo[1]>.5 and hi[2]<.7 and hi[3]<.5,hi[0]<.15 or hi[1]<.5 or lo[2]>.7 or lo[3]>.5])
    x=np.array(x,float);e=np.nanmedian(x[:,:6],0)
    print(f'{name:52s} r10 {e[4]:.2f} r500 {e[5]:.2f} L {e[1]:.2f} W {e[2]:.2f} K {e[3]:.2f} | 支持 {x[:,6].mean():.2f} 棄却 {x[:,7].mean():.2f}',flush=True)
print('600人, 4錯視, 信頼性0.5/0.6')
for cv in(.2,.3):
    for ch in(.2,.3,.5,.7): go(f'gain: 10msの変動係数{cv}, 残る割合の変動係数{ch}','gain',(cv,.5,ch))
for ch in(.3,.5): go(f'tau: 10msの変動係数0.3, C と時定数の対数の幅{ch}','tau',(.3,.5,ch))
for keep in(1,.7,.4): 
    for J in(.4,.25): go(f'resp: 見えの時間をまたぐ相関{keep}, 答えの傾き{J}倍に','resp',(.25,.25,keep,J))
