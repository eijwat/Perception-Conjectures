import numpy as np
D='/home/deephp/Claude/Perception-Conjectures/data/gaze/things/'
z=np.load(D+'view.npz'); X,s=z['X'],z['s']; I=X[:,:3].astype(int)-1; c=X[:,3].astype(int)-1; rt=X[:,4]; nc=X[:,5].astype(int); hit=X[:,6].astype(int); tr=X[:,7].astype(int); N=len(c); o=I[np.arange(N),c]
E=np.loadtxt(D+'emb49.txt'); G=(E@E.T).astype(np.float32)
sc=np.stack([G[I[:,1],I[:,2]],G[I[:,0],I[:,2]],G[I[:,0],I[:,1]]],1); p=np.exp(sc-sc.max(1,keepdims=True)); p/=p.sum(1,keepdims=True)
print('予測の当たり(並びの番号が合っているか)',(p.argmax(1)==c).mean().round(3),'平均予測確率',p[np.arange(N),c].mean().round(3))
Y=np.zeros((N,3)); Y[np.arange(N),c]=1; R=Y-p
# 前の試行L個前: 今の各物と「前の仲間はずれ」「前の対の物」の近さ(中心化) と 残りの関係
Gc=G-G.mean(0,keepdims=True); 
rng=np.random.default_rng(0)
for L in(1,2,3,5,8,-1,-3):
    if L>0: t=np.arange(L,N); q=t-L
    else: t=np.arange(0,N+L); q=t-L
    k=(hit[t]==hit[q])&(s[t]==s[q])&(tr[t]-tr[q]==L); t,q=t[k],q[k]
    A=Gc[o[q][:,None],I[t]]; r1,r2=(c[q]+1)%3,(c[q]+2)%3; B=(Gc[I[q,r1][:,None],I[t]]+Gc[I[q,r2][:,None],I[t]])/2
    out=[]
    for V in(A,B):
        V=V-V.mean(1,keepdims=True); x=(V*R[t]).sum(1); den=(V*V*1).sum(); u=np.bincount(s[t],x); d=np.bincount(s[t],(V*V).sum(1)); b=u.sum()/d.sum(); jk=u-b*d; se=np.sqrt((jk**2).sum())/d.sum(); out.append((round(b*1e3,3),round(b/se,1)))
    print('遅れ',L,'前の仲間はずれとの近さ 係数x1000, z',out[0],' 前の対との近さ',out[1])
# くり返しの向き
key=np.sort(I,1); kk=key[:,0]*1854*1854+key[:,1]*1854+key[:,2]; r=np.argmax(key==o[:,None],1); od=np.lexsort((tr,hit,kk,s)); a,b=od[:-1],od[1:]; m=(kk[a]==kk[b])&(s[a]==s[b])&(hit[a]==hit[b])&(tr[b]>tr[a]); a,b=a[m],b[m]
u,g=np.unique(kk[a],return_inverse=True); M=np.zeros((len(u),3,3)); np.add.at(M,(g,r[a],r[b]),1); print('同じHIT内',len(a),'組',len(u)); 
zf=[]
for i in range(len(u)):
    for x,y in((0,1),(0,2),(1,2)):
        n=M[i,x,y]+M[i,y,x]
        if n>=6: zf.append((M[i,x,y]-M[i,y,x])/np.sqrt(n))
zf=np.array(zf); print('向きの偏り z: 数',len(zf),'標準偏差',zf.std().round(2),'最大',np.abs(zf).max().round(2) if len(zf) else '')
gap=tr[b]-tr[a]; print('間隔ごとの一致',[(int(x),round(float((r[a]==r[b])[gap==x].mean()),3),int((gap==x).sum())) for x in np.unique(gap)[:20]])
np.save(S:='/tmp/claude-1000/s/935508698358/scratchpad/explorer/t3_p.npy',p.astype(np.float32))
