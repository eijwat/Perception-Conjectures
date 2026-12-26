"""細胞の種類ごとの一致、鏡の差(A)の一致、答えの大きさ別の一致。"""
import numpy as np,glob,sys
sys.path.insert(0,'analysis/same')
fs=sorted(glob.glob('data/analysis/same1/n*.npz'));D=[np.load(f) for f in fs];nm=list(D[0]['names']);F=np.stack([d['flow'] for d in D]).astype(float);n=len(F);F-=F[:,:1]
g=lambda p:[i for i,x in enumerate(nm) if x.startswith(p)]
xy=np.load('data/analysis/same1/rc.npy');dy,dx=xy.T;r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max())
T=((F[:,:,0]*(-dy/np.maximum(r,1))-F[:,:,1]*(dx/np.maximum(r,1)))[:,:,m]).mean(-1)
print('A(C): 負の網/正の網/平均');Cs=[16,48,80,128,175,207,239];A=np.stack([(T[:,nm.index(f'ring{c}o')]-T[:,nm.index(f'ring{c}m')])/2 for c in Cs],1)
for c,a in zip(Cs,A.T): print(c,(a<0).sum(),(a>0).sum(),a.mean().round(4),'S',end=' | ')
B=A-A.mean(1,keepdims=True);Z=B/np.linalg.norm(B,axis=1,keepdims=True);iu=np.triu_indices(n,1);print('\nA(C)の曲線の網どうしの相関',np.mean((Z@Z.T)[iu]).round(3))
def agree(X):   # 網,図,次元 -> 図ごとの平均相関
    X=X-X.mean(-1,keepdims=True);X=X/np.maximum(np.linalg.norm(X,axis=-1,keepdims=True),1e-12);s=X.sum(0);return ((s**2).sum(-1)-n)/(n*(n-1))
# 円盤: 鏡の差の場 と 和の場
o=[nm.index(f'ring{c}o') for c in Cs];q=[nm.index(f'ring{c}m') for c in Cs]
print('円盤 差の場の一致',agree(((F[:,o]-F[:,q])/2).reshape(n,7,-1)).round(3),'和の場',agree(((F[:,o]+F[:,q])/2).reshape(n,7,-1)).round(3))
# 図の平均(共通のくせ)を引いたあと
for p in('still','move'):
    k=g(p);X=F[:,k];X=X-X.mean(1,keepdims=True);print(p,'くせを引いたあと',agree(X.reshape(n,12,-1)).mean().round(3))
# 細胞の種類
ty=np.load('data/analysis/same1/types.npy',allow_pickle=True);Ac=np.stack([d['act'] for d in D]).astype('f4');Ac=Ac-Ac[:,:1]
o=[]
for t in dict.fromkeys(ty):
    ix=np.where(ty==t)[0]
    if len(ix)<700: continue
    o.append((t,agree(Ac[:,g('still')][:,:,ix]).mean(),agree(Ac[:,g('move')][:,:,ix]).mean()))
o.sort(key=lambda x:-x[1]);print('種類 止 動');print(' '.join(f'{t}:{a:.2f}/{b:.2f}' for t,a,b in o))
