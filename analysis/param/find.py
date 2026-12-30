"""引数なし: 見つける(公開と前40だけ)。引数 confirm 名...: 新40で確かめる。"""
import numpy as np,glob,os,sys;from scipy.stats import rankdata
z=np.load('data/analysis/param/param.npz');N=list(z['N']);T,E=list(z['T']),list(z['E']);X=[];L=[]
for k,nm,l in (('edges_syn_strength','線',E),('nodes_time_const','時定数',T),('nodes_bias','休み',T),('gray','灰色の活動',T),('sd','蛇での散らばり',T)): X.append(z[k].astype(float));L+=[f'{nm} {a}' for a in l]
X=np.concatenate(X,1);rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];cy,cx=rc[:,0],rc[:,1];r=np.hypot(cx,cy);M=(r>=.35*r.max())&(r<=.98*r.max());g1=set(range(4,24))|set(range(44,64));G=np.array(['p' if q[0]=='p' else 'n1' if int(q[1:]) in g1 else 'n2' for q in N])
def y(q):
    F=np.load(f'data/analysis/func/dt/{q}.npy')[1].astype(float);k=F[:9].reshape(3,3,2,721);t=((-cy*k[:,:,0]-cx*k[:,:,1])/np.maximum(r,1))[...,M].mean(-1);a=np.radians(np.arange(6)*60+10)[:,None];d=F[9:21].reshape(2,6,2,721);u,v=d[:,:,0],-d[:,:,1];return -(t[:,0]-t[:,1]).mean()/2,((u*np.cos(a)+v*np.sin(a)).sum(-1)/np.sqrt((u**2+v**2).sum(-1)*721)).mean()
st=lambda a:(lambda k:(k-k.mean(0))/np.maximum(k.std(0),1e-9))(np.apply_along_axis(rankdata,0,a))
def res(a,b): return a-b*((a*b).mean(0))[None]
if len(sys.argv)<2:
    use=[q for q in ('p','n1')];D={};rng=np.random.default_rng(0);nul=[]
    for g in use: i=np.where(G==g)[0];Y=np.array([y(N[j]) for j in i]);D[g]=(st(X[i]),st(Y[:,:1]),st(Y[:,1:]))
    def score(perm):
        R=[]
        for g in use: a,s,_=D[g];s=s[rng.permutation(len(s))] if perm else s;R.append((a*s).mean(0))
        return np.where(np.sign(R[0])==np.sign(R[1]),np.minimum(abs(R[0]),abs(R[1])),0),R
    sc,R=score(0);th=np.percentile([score(1)[0].max() for _ in range(1000)],95);print('数',X.shape[1],'線(並べかえ95%)',th.round(3),'こえた',(sc>th).sum());O=np.argsort(-sc)[:30]
    for i in O:
        c=[]
        for g in use: a,s,w=D[g];p,q=res(a[:,[i]],w),res(s,w);c.append((p*q).mean()/p.std()/q.std())
        print('★' if sc[i]>th else '  ',f'{L[i]:26s} 公開 {R[0][i]:+.2f} 前40 {R[1][i]:+.2f} | 向きをそろえると {c[0]:+.2f} {c[1]:+.2f}')
else:
    i=np.where(G=='n2')[0];Y=np.array([y(N[j]) for j in i]);rng=np.random.default_rng(1)
    for n in sys.argv[2:]:
        x=X[i,L.index(n)];co=lambda b:(st(x[b,None])*st(Y[b,:1])).mean();B=[co(rng.integers(0,len(i),len(i))) for _ in range(3000)];a,s,w=st(x[:,None]),st(Y[:,:1]),st(Y[:,1:]);p,q=res(a,w),res(s,w);print(f'{n}: 新40 {co(np.arange(len(i))):+.2f} 95%幅',np.percentile(B,[2.5,97.5]).round(2),f'向きをそろえると {(p*q).mean()/p.std()/q.std():+.2f}')
