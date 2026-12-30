"""本物の動きは残るのに、錯視だけが変わる型。速さ4の向きが0.9倍以上残る型だけ。蛇は「速さ2・4への答えの変わり方」で割る。"""
import numpy as np
Z=np.load('data/analysis/silence/val.npz');V,K=Z['V'],list(Z['K']);T=[str(t) for t in Z['types']];N=[str(x) for x in Z['nets']];b=V[:,:1];k=K.index;pub=np.array([n[0]=='p' for n in N])
R=V/b;gain=(R[:,:,k('速2 大')]+R[:,:,k('速4 大')])/2;S=R[:,:,k('蛇')]-gain
print('型 | 向き4 答えの大きさ | 蛇の比 | 蛇-大きさ 公開8 育て8 同符号 | 看柱 足踏み 誘導 基本波 重ね縞(差)')
rows=[]
for i in range(1,66):
    if np.median(R[:,i,k('速4 向')])<.9: continue
    s=S[:,i];rows.append((abs(np.median(s)),i,s))
for _,i,s in sorted(rows,key=lambda x:-x[0])[:18]:
    e=[np.median(V[:,i,k(n)]-b[:,0,k(n)]) for n in ('看柱','足踏み','誘導','基本波ぬき','重ね縞')];q=[max((V[:,i,k(n)]>b[:,0,k(n)]).mean(),(V[:,i,k(n)]<b[:,0,k(n)]).mean()) for n in ('看柱','足踏み','誘導','基本波ぬき','重ね縞')]
    print(f'{T[i]:9s}| {np.median(R[:,i,k("速4 向")]):.2f} {np.median(gain[:,i]):.2f} | {np.median(R[:,i,k("蛇")]):.2f} | {np.median(s[pub]):.2f} {np.median(s[~pub]):.2f} {max((s>0).sum(),(s<0).sum())}/16 |',*[f'{x:.2f}({y:.2f})' for x,y in zip(e,q)])
print('ほかの錯視で、動きが残り、16網中14以上で同じ向きに変わる型')
for n in ('ピンナ','看柱','足踏み','誘導','基本波ぬき','重ね縞','オオウチ'):
    d=(V[:,:,k(n)]-b[:,:,k(n)])/abs(np.median(b[:,0,k(n)]));L=[(abs(np.median(d[:,i])),T[i],np.median(d[:,i])) for i in range(1,66) if np.median(R[:,i,k('速4 向')])>=.9 and max((d[:,i]>0).sum(),(d[:,i]<0).sum())>=14];print(n,*[f'{t} {v:+.2f};' for _,t,v in sorted(L,reverse=True)[:7]])
