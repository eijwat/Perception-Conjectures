"""錯視どうし、錯視と機能の順位相関。公開50と前40で見つける(新40は hold を付けた時だけ)。"""
import sys;sys.path.insert(0,'analysis/pairs')
from measure import *;from scipy.stats import spearmanr
P=[f'p{i:02d}' for i in range(50)];A4=[f'n{i:02d}' for i in list(range(4,24))+list(range(44,64))]
R=[];Q=[];fn=TH[7:-1]
for g in (P,A4):
    n,V,h,_=M(g);R.append(spearmanr(V)[0]);X=np.array([[col(q,f) for f in fn] for q in g]);Q.append(np.array([[spearmanr(V[:,j],X[:,k])[0] for k in range(len(fn))] for j in range(len(n))]))
    print('半分どうし',*[f'{k}{spearmanr(h[0,:,j],h[1,:,j])[0]:.2f}' for j,k in enumerate(n) if np.isfinite(h[0,0,j])],'| 正の割合',*[f'{k}{(V[:,j]>0).mean():.2f}' for j,k in enumerate(n)])
print('錯視どうし(公開50/前40)、弱いほうの強さの順')
L=[(min(abs(R[0][i,j]),abs(R[1][i,j])) if R[0][i,j]*R[1][i,j]>0 else 0,i,j) for i in range(len(n)) for j in range(i)]
for s,i,j in sorted(L,reverse=True)[:22]: print(f'  {n[i]} × {n[j]}: {R[0][i,j]:.2f} / {R[1][i,j]:.2f}')
print('錯視ごとに、関係の強い機能');v=np.where(Q[0]*Q[1]>0,np.minimum(abs(Q[0]),abs(Q[1])),0)
for j,k in enumerate(n): o=np.argsort(-v[j])[:5];print(' ',k,'|',*[f'{fn[a]} {Q[0][j,a]:.2f}/{Q[1][j,a]:.2f};' for a in o],'| 速さ2の向き',f"{Q[0][j,fn.index('speed2 向')]:.2f}/{Q[1][j,fn.index('speed2 向')]:.2f}")
