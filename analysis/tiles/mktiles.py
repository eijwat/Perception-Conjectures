"""白黒の時空タイル(横4×時間4、65536通り)を、ずらしの重なりを除いて数え、二点の相関が左右まったく同じ物を選ぶ。"""
import numpy as np
A=((np.arange(65536)[:,None]>>np.arange(16))&1).astype(np.int8).reshape(-1,4,4)   # [時間,横]
w=1<<np.arange(16);code=lambda X:(X.reshape(len(X),16)*w).sum(1)
canon=np.min([code(np.roll(A,(i,j),(1,2))) for i in range(4) for j in range(4)],0)
mir=canon[code(A[:,:,::-1])];rep=np.unique(canon);R=A[rep]
s=R.astype(int);C=np.stack([[(s*np.roll(s,(dt,dx),(1,2))).sum((1,2)) for dx in range(4)] for dt in range(4)]).transpose(2,0,1)
asym=(C[:,:,1]-C[:,:,3]);chir=mir[rep]!=rep;zero=(asym==0).all(1)
print('ずらしを除いた数',len(rep),'左右が別もの',chir.sum(),'そのうち二点の相関が左右同じ',(chir&zero).sum())
np.savez('data/analysis/tiles/tiles.npz',rep=rep,mir=np.searchsorted(rep,mir[rep]),R=R,asym=asym,chir=chir,zero=zero)
for i in np.where(chir&zero)[0][:12]: print(rep[i],[''.join('#' if v else '.' for v in r) for r in R[i]],'白',R[i].sum())
