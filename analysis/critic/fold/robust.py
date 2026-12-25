"""受け手が線の上に順に並び重なり合う時、∫CiCj の固有ベクトルの符号の変わる回数。
軸を捨てない。受け手が n 種なら軸は n 本。感度の倍率、光のかたより、光のなめらかさを大きく変える。"""
import numpy as np
from fold import cones,zeros
rng=np.random.default_rng(1)
def ch(v): v=v[abs(v)>1e-6*abs(v).max()]; return int((np.sign(v[:-1])!=np.sign(v[1:])).sum())
def eig(C,K=None):
    M=C.T@C if K is None else C.T@K@C; w,V=np.linalg.eigh(M); return V[:,np.argsort(-w)]
def trial(nm,C,N=2000):
    n=C.shape[1]; ok=np.zeros(n); Z=[];ends=0;D=abs(nm[:,None]-nm)
    for _ in range(N):
        g=10**rng.uniform(-1,1,n); T=rng.uniform(-2,2); e=(nm/550)**T
        X=C/C.max(0)*g*e[:,None]; c=rng.choice([0,5,20,50,100,300]); K=None if c==0 else np.exp(-D/c)
        V=eig(X,K)
        for j in range(n): ok[j]+=ch(V[:,j])==j
        if n>=3:
            r=(C/C.max(0)*g)@V[:,2]; z=zeros(nm,r); ends+=r[0]*r[-1]>0
            if len(z)==2: Z.append(z)
    print('  k本めの軸で符号の変わりが k-1 回の割合',np.round(ok/N,3))
    if n>=3: Z=np.array(Z);print('  軸3: 両端が同じ符号',round(ends/N,3),' 0になる波長 5/50/95%:',np.percentile(Z,[5,50,95],axis=0).astype(int).tolist(),'二回の割合',round(len(Z)/N,2))
nm,C=cones(400,700,2)
print('人の3種(受け手の順 S,M,L)');trial(nm,C[:,::-1])
print('人、Lの盛り上がりなし');trial(nm,cones(400,700,2,False)[1][:,::-1])
print('1型(S,M)');trial(nm,C[:,[2,1]]);print('2型(S,L)');trial(nm,C[:,[2,0]])
def gov(nm,m):  # Govardovskii 2000 A1 の型(α帯とβ帯)
    x=m/nm;a=.8795+.0459*np.exp(-(m-300)**2/11940)
    al=1/(np.exp(69.7*(a-x))+np.exp(28*(.922-x))+np.exp(-14.9*(1.104-x))+.674)
    return al+.26*np.exp(-((nm-(189+.315*m))/(-40.5+.195*m))**2)
n4=np.arange(330,701,2.)
for name,p in (('金魚に近い4種 356,447,537,623',(356,447,537,623)),('鳥に近い4種 370,450,510,570',(370,450,510,570)),('8種 等間隔 340-620',np.linspace(340,620,8))):
    G=np.stack([gov(n4,m) for m in p],1); print(name);trial(n4,G,1000)
    V=eig(G/G.max(0)); 
    if len(p)==4: print('  軸の重み(紫外→赤)',np.round(V.T,2).tolist())
print('面積1: 軸3の重み S,M,L',np.round(eig(C[:,::-1]/C[:,::-1].sum(0))[:,2],3))
# S の寄与: 紫(420,440nm)の赤みのうち S の分
for nn in ('最大1','面積1'):
    X=C/(C.max(0) if nn=='最大1' else C.sum(0)); v=eig(X)[:,2]; v=v*np.sign(v[0])
    for w in (410,420,440,460): i=np.where(nm==w)[0][0]; print(nn,w,'L,M,Sの足し分',np.round(X[i]*v/abs(X@v).max(),3),'合計',round(float(X[i]@v/abs(X@v).max()),3))
