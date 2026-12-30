"""4つの明るさのブロック(黒・暗い灰・白・明るい灰)を並べた蛇と、ひと組ごとに交互にひっくり返した対照。
引数: 受け持ち 数。公開の網0〜19。組の数18と12、位相3つ。流れをそのまま保存する。
見る物: 輪全体の回転と、組ごとの向きの符号をかけた「組の中の動き」。ひっくり返した円盤は左右対称なので、輪全体の回転が0に近いのは作りで決まっている。"""
import sys;sys.path.insert(0,'analysis/same')
from fv import *
torch.set_num_threads(2);w,n=map(int,sys.argv[1:3]);B=[0,64,255,192];ims=[];lab=[]
for N in (18,12):
    for ph in (0,1/3,2/3):
        for k,s in (('蛇',B*N),('鏡',B[::-1]*N),('交互',(B+B[::-1])*(N//2))): ims.append(ring(s,1,phase=ph*720/N));lab.append((N,ph,k))
S=render(ims).expand(-1,12,-1,-1);import os
with torch.no_grad():
    for i in range(20)[w::n]:
        q=f'data/analysis/func/flip_{i:03d}.npz'
        if os.path.exists(q): continue
        net,dec=load(i);f=[]
        for b in range(0,len(S),6): X=S[b:b+6];f.append(dec(net.simulate(X,.02,initial_state=net.fade_in_state(1.0,.02,X[:,0])))[:,6:].mean(1).numpy())
        np.savez(q,f=np.concatenate(f),rc=rc())
