import pickle,numpy as np,pandas as pd,h5py,os
from scipy.stats import spearmanr,rankdata
os.chdir('/home/deephp/Claude/Perception-Conjectures')
class S:  # 中身を実行しない入れ物
    def __init__(s,*a,**k):pass
    def __setstate__(s,x): s.__dict__.update(x if isinstance(x,dict) else {'st':x})
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if m.startswith('numpy') and n in('_reconstruct','ndarray','dtype','scalar'):
            import numpy.core.multiarray as q
            return {'_reconstruct':q._reconstruct,'ndarray':np.ndarray,'dtype':np.dtype,'scalar':q.scalar}[n]
        return type(n,(S,),{})
o=U(open('data/models/flyvis/results/flow/0000/umap_and_clustering/T4c.pickle','rb')).load()
lab=np.array(o.labels);print('T4c labels',np.bincount(lab),len(lab))
def rd(p):
    with h5py.File(p) as f: return np.array(f[list(f.keys())[0]]).ravel()
L=np.array([rd(f'data/models/flyvis/results/flow/0000/{i:03d}/validation/loss.h5').min() for i in range(50)])
E=pd.read_csv('data/literature/midd_repo/official50_sintel_epe.csv').fixed_eval_epe.values
D=[np.load(f'data/analysis/same1/n{i:03d}.npz') for i in range(50)];nm=list(D[0]['names']);F=np.stack([d['flow'] for d in D]).astype(float);F-=F[:,:1]
dy,dx=np.load('data/analysis/same1/rc.npy').T;r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
T=((F[:,:,0]*(-dy/np.maximum(r,1))-F[:,:,1]*(dx/np.maximum(r,1)))[:,:,m]).mean(-1)
A={c:(T[:,nm.index(f'ring{c}o')]-T[:,nm.index(f'ring{c}m')])/2 for c in(48,80,175,207)}
sw=(A[175]+A[207]-A[48]-A[80])/2;W=(A[207]-A[48])/2
rms=np.sqrt((F**2).sum(2).mean(-1));g=lambda p:[i for i,x in enumerate(nm) if x.startswith(p)];ring,mv=rms[:,g('ring')].mean(1),rms[:,g('move')].mean(1)
def par(x,y,Z):
    Z=np.column_stack([np.ones(len(x))]+Z);f=lambda v:v-Z@np.linalg.lstsq(Z,v,rcond=None)[0];return np.corrcoef(f(rankdata(x)),f(rankdata(y)))[0,1]
rng=np.random.default_rng(0)
def pp(x,y,Z,n=5000):
    c=par(x,y,Z);return round(c,2),round(np.mean([abs(par(rng.permutation(x),y,Z))>=abs(c) for _ in range(n)]),3)
for nme,x in(('検証の誤差',L),('15場面の誤差',E)):
  for wn,w in(('sw',sw),('W',W)):
    print(nme,wn,'全体',np.round(spearmanr(x,w),3),'大きさを引く',pp(x,w,[rankdata(ring),rankdata(mv)]),'T4c群を引く',pp(x,w,[(lab==k)*1. for k in(1,2)]),'両方',pp(x,w,[rankdata(ring),rankdata(mv)]+[(lab==k)*1. for k in(1,2)]))
    for k in range(3): i=lab==k;print('   群',k,i.sum(),'誤差中央',np.median(x[i]).round(4),'W中央',np.median(w[i]).round(4),'群の中',np.round(spearmanr(x[i],w[i]),3))
    t=np.argsort(x)[:40];print('   良い40',np.round(spearmanr(x[t],w[t]),3),'良い25',np.round(spearmanr(x[np.argsort(x)[:25]],w[np.argsort(x)[:25]]),2),'悪い25',np.round(spearmanr(x[np.argsort(x)[25:]],w[np.argsort(x)[25:]]),2))
# 範囲をせばめるだけでどこまで落ちるか: 誤差はそのまま、W を正規の関係で作る
def sim(rho,n=4000):
    z=(L-L.mean())/L.std();o=[];k=np.argsort(L)[:40]
    for _ in range(n):
        a=rng.normal()*0; y=-rho*z+np.sqrt(1-rho**2)*rng.normal(size=50);o.append(-spearmanr(L[k],y[k])[0])
    return np.quantile(o,[.025,.5,.975]).round(2),np.mean(np.array(o)<=.19).round(2)
print('範囲をせばめた時の見込み rho .45',sim(.45),'.55',sim(.55));print('誤差の分布',np.sort(L).round(3)[[0,10,20,30,39,40,45,49]])
R='data/literature/midd_repo/';d=pd.read_csv(R+'learning_normalized_metrics.csv');e=pd.read_csv(R+'r10_fixed_eval_epe.csv');d['seed']=d.seed.astype(int);e['seed']=e.seed.astype(int)
q=lambda t:t[(t.optimizer_step>=50000)&(t.optimizer_step<=100000)]
x=q(e).groupby('seed').fixed_eval_epe.mean();P=q(d).groupby(['seed','group'])[['A','G']].mean().unstack()
w=(P['A']['3MIDD_207']-P['A']['3MIDD_048'])/2;G=(P['G']['3MIDD_207']+P['G']['3MIDD_048'])/2
print('14個',np.round(spearmanr(x,w),3),'大きさGと誤差',np.round(spearmanr(x,G),3),'W/G',np.round(spearmanr(x,w/G),3),'Gを引く',pp(x.values,w.values,[rankdata(G)]))
print('一つ抜き',sorted(round(spearmanr(x.drop(i),w.drop(i))[0],2) for i in x.index),'良い9個',np.round(spearmanr(x.sort_values()[:9],w[x.sort_values().index[:9]]),2));k=q(e).groupby('seed').optimizer_step.agg(['count','max']);print(k.T.to_string())
b=[spearmanr(x.values[j],w.values[j])[0] for j in rng.integers(0,14,(4000,14))];print('ブートストラップ95%',np.nanquantile(b,[.025,.975]).round(2))
