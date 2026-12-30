"""止めた時の変わり方。中央値と、16網で符号がそろう割合。大きく変わる型だけ。"""
import numpy as np
Z=np.load('data/analysis/silence/val.npz');V,K=Z['V'],list(Z['K']);T=[str(t) for t in Z['types']];b=V[:,:1];sd=np.median(abs(np.median(b[:,0],0)))
print('もと',dict(zip(K,np.median(b[:,0],0).round(3))))
ab={'ピンナ','看柱','重ね縞','オオウチ'}
print('型 |',*K)
D=V-b;rel=D/np.maximum(abs(b),1e-3);m=np.median(rel,0);same=abs(np.sign(D).mean(0))
for i in np.argsort(-abs(m).max(1)):
    if i==0 or abs(m[i]).max()<.2: continue
    print(f'{T[i]:6s}|',*[f'{m[i,j]:6.2f}{"*" if same[i,j]>=.75 else " "}' for j in range(len(K))])
