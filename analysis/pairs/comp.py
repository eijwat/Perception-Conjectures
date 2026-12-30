"""部品の縞への答えだけで、看柱 × 重ね縞 を説明できるか。"""
import sys;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import spearmanr,rankdata
L3=[str(x).split('|') for x in np.load('data/analysis/pairs/stim3.npz')['label']];W=slice(2,8);al=r<170;R=lambda a,b:spearmanr(a,b)[0]
def pc(u,v,*z):
    Z_=np.stack([rankdata(x) for x in z]+[np.ones(len(u))],1);e=lambda a:(lambda q:q-Z_@np.linalg.lstsq(Z_,q,rcond=None)[0])(rankdata(a));return np.corrcoef(e(u),e(v))[0,1]
def three(q):
    F=np.load(f'data/analysis/pairs/s3/{q}.npy').astype(float);v=np.stack([F[:,W,0][:,:,al].mean((1,2)),-F[:,W,1][:,:,al].mean((1,2))],1);g=np.zeros(2);p=[]
    for a in (0,90,180,270):
        for s in (1,-1):
            k=[L3.index(['comp',str(i),str(a),str(s)]) for i in (0,1)]
            for i,d in enumerate((20,55)): t=np.radians(a+s*d);g[i]+=(v[k[i]]@[np.cos(t),np.sin(t)])/8
            x,y=v[k[0]]+v[k[1]];b=np.radians(a);p.append(s*dg(np.arctan2(-x*np.sin(b)+y*np.cos(b),x*np.cos(b)+y*np.sin(b))))
    return g[1]/g[0],np.mean(p)
for lab,G in (('公50',[f'p{i:02d}' for i in range(50)]),('前40',[f'n{i:02d}' for i in list(range(4,24))+list(range(44,64))]),('新40',[f'n{i:02d}' for i in list(range(24,40))+list(range(64,88))])):
    n,V,h,_=M(G);ba,pl=V[:,n.index('看柱')],V[:,n.index('重ね縞')];t=np.array([three(q) for q in G]);nl=pl-t[:,1]
    print(lab,'遅/速の答えの比 中央',np.median(t[:,0]).round(2),'1本ずつの足し算の角度',np.quantile(t[:,1],[.25,.5,.75]).round(1),'本物',np.median(pl).round(1),'| 重ね縞×足し算',R(pl,t[:,1]).round(2),'看柱×足し算',R(ba,t[:,1]).round(2),'看柱×比',R(ba,t[:,0]).round(2),'| 看柱×重ね縞',R(ba,pl).round(2),'足し算をそろえて',pc(ba,pl,t[:,1]).round(2),'足し算と比をそろえて',pc(ba,pl,t[:,1],t[:,0]).round(2),'| 看柱×(本物-足し算)',R(ba,nl).round(2))
