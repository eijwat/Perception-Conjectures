"""C0027: 対立説の一番よい模型が「10ミリ秒でそろい、500ミリ秒でばらばら」を出すか、何で分けられるか。
人のデータではない。値は錯視量をその条件の平均で割ったもの(平均1)からのずれ。同じ割合の利得はこの単位で消える。
q = 日をまたぐ共分散だけで計算: r10, r500, L=(10ms錯視i と 500ms錯視j)/(10ms i と 10ms j), V=真の分散の比(500/10), W=同じ錯視の10-500相関
K = 対比と無関係な課題3つの共通因子と、10msの錯視の共通因子の相関"""
import numpy as np
rng=np.random.default_rng(27); off=~np.eye(4,dtype=bool)
def z(n,v,k=None): return rng.normal(0,np.sqrt(v),(n,k or 1))
def world(m,n):
    ctl=lambda F,c: np.sqrt(c)*F/np.sqrt(.5)+z(n,1-c)+z(n,1,3)          # 課題の共通分散のうちcがF
    F=z(n,.5); w=z(n,.5,4)
    if m=='C0027 埋もれる': a=F+w; b=a+z(n,4,4); C=ctl(F,.04)
    if m=='同じ割合の利得': a=F+w; b=a.copy(); C=ctl(F,.04)
    if m=='短い光だけの共通差': g=z(n,.1); f=g+z(n,.4); a=f+w; b=g+.7*w+z(n,.655,4); C=ctl(f,1.)
    if m=='同上(課題が半分だけ映す)': g=z(n,.1); f=g+z(n,.4); a=f+w; b=g+.7*w+z(n,.655,4); C=ctl(f,.5)
    if m=='床(500msに固有の測定の癖)': a=F+w; b=a+z(n,4,4); C=ctl(F,.04)   # 0.07倍に縮んだ錯視に固定の癖が乗る=上と同じ式
    if m=='どの長さでも効く感度': a=F+w; b=a+z(n,4,4); C=ctl(F,1.)
    if m=='同上(課題が半分だけ映す) ': a=F+w; b=a+z(n,4,4); C=ctl(F,.5)
    return a,b,C
def stat(d):
    a1,a2,b1,b2,c1,c2=d; n=len(a1)
    def X(p,q): p=p-p.mean(0);q=q-q.mean(0);return p.T@q/(n-1)
    A=X(a1,a2);A=(A+A.T)/2;B=X(b1,b2);B=(B+B.T)/2;H=(X(a1,b2)+X(a2,b1))/2
    C=X(c1,c2);C=(C+C.T)/2;M=(X(a1,c2)+X(a2,c1))/2
    va,vb=np.trace(A)/4,np.trace(B)/4; o3=~np.eye(3,dtype=bool)
    return [A[off].mean()/va,B[off].mean()/vb,H[off].mean()/A[off].mean(),vb/va,np.trace(H)/4/np.sqrt(va*vb),
            M.mean()/np.sqrt(max(A[off].mean(),1e-6)*max(C[o3].mean(),1e-6))]
def run(m,n,R=300,ra=.5,rb=.6):
    S=[]
    for _ in range(R):
        a,b,C=world(m,n); ea=a.var()*(1-ra)/ra; eb=b.var()*(1-rb)/rb
        S.append(stat([a+z(n,ea,4),a+z(n,ea,4),b+z(n,eb,4),b+z(n,eb,4),C+z(n,.8,3),C+z(n,.8,3)]))
    return np.array(S)
if __name__=='__main__':
    print('N=300, 信頼性0.5/0.6。中央値[2.5%,97.5%]  r10 r500 L V W K')
    for m in ['C0027 埋もれる','同じ割合の利得','短い光だけの共通差','同上(課題が半分だけ映す)','床(500msに固有の測定の癖)','どの長さでも効く感度','同上(課題が半分だけ映す) ']:
        S=run(m,300); q=np.percentile(S,[50,2.5,97.5],axis=0)
        print(m,'|',' '.join('%.2f[%.2f,%.2f]'%tuple(q[:,i]) for i in range(6)))
    for n in (200,300,500):
        a=run('C0027 埋もれる',n)[:,2]; b=run('短い光だけの共通差',n)[:,2]
        print('n',n,'L の標準誤差: C0027 %.2f / 短い光だけ %.2f; L>0.6 の割合 %.2f / %.3f'%(a.std(),b.std(),(a>.6).mean(),(b>.6).mean()))
    print('床: 500msの真の分散のうち測定の癖の割合 f のとき、真のr500は 0.5(1-f):',{f:round(.5*(1-f),2) for f in(.1,.2,.4,.8)})
