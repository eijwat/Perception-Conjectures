"""フェードする円盤(20578-20588)で、GIFのコマそのものに「回転の信号」が入っているかを調べる。
輪に沿った色の並びを取り、輝度・L-M・各原色ごとに、相関型の動き検出(右回り−左回り)を計算する。+は時計回り。
記述の向き: n=フェードアウト反時計/イン時計, r=逆, b=両方時計。人の見えではなく、刺激の計算である。"""
import sqlite3,sys
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter1d
db=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True)
lab={20578:'白 n',20579:'黒 少ない',20580:'青 n',20581:'赤 r',20582:'緑 n',20583:'黄 n',20585:'橙 r',20586:'マゼンタ r',20587:'赤緑円盤・赤 b',20588:'赤緑円盤・緑 n'}
DT=5
def lin(c): c=c/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def prof(F,cx,cy,r,n=1440):
    t=np.arange(n)/n*2*np.pi          # 画面のyは下向きなので、角が増える向き=時計回り
    return np.stack([map_coordinates(F[...,k],[cy+r*np.sin(t),cx+r*np.cos(t)],order=1) for k in range(3)],-1)
def ch(P):
    L=lin(P); R,G,B=L[...,0],L[...,1],L[...,2]
    Y=.2126*R+.7152*G+.0722*B
    l=.3139*R+.6395*G+.0466*B; m=.1554*R+.7579*G+.0867*B
    f=lambda x:np.log(x+.02)
    return {'輝度(線形)':Y,'輝度(圧縮)':f(Y),'L錐体(圧縮)':f(l),'M錐体(圧縮)':f(m),'L-M':f(l)-f(m)}
def mot(X,s=12,tau=40):
    X=gaussian_filter1d(X,s,axis=1,mode='wrap'); X=X-X.mean(1,keepdims=True)
    a=np.exp(-DT/tau); lp=np.zeros_like(X); y=X[0].copy()
    for i in range(len(X)): y=a*y+(1-a)*X[i]; lp[i]=y
    d=2*s
    num=(lp*np.roll(X,-d,1)-X*np.roll(lp,-d,1)).sum(1)   # 後で時計回り側に来る→正
    return num
res={}
for i in lab:
    dk,r=db.execute("select i.disk,i.rel_path from images i join items t on t.image_sha256=i.sha256 where t.id=?",(i,)).fetchone()
    im=Image.open(f'/run/media/deephp/{dk}/illusions/{r}'); F=[];D=[]
    for f in range(im.n_frames): im.seek(f);F.append(np.array(im.convert('RGB')).astype(float));D.append(im.info['duration'])
    b=int(np.argmin([f.std((0,1)).sum() for f in F]))
    cx,cy=150,150
    g=(np.abs(F[0]-153).sum(-1)>60)[:300,:300]; ys,xs=np.nonzero(g); cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2; rad=(xs.max()-xs.min())/2
    out={}
    for fr in (.8,.55):
        P=[prof(f,cx,cy,rad*fr) for f in F]; Ps=np.concatenate([np.repeat(p[None],d//DT,0) for p,d in zip(P,D)]); Ps=np.concatenate([Ps]*3)
        T=sum(D)//DT; edges=np.cumsum([0]+D)//DT
        for k,X in ch(Ps).items():
            m=mot(X)[T:2*T]; mm=np.abs(X-X.mean(1,keepdims=True)).max()**2*X.shape[1]
            o=m[edges[1]:edges[b]+40].sum()*1e3/mm; n=m[edges[b+1]:].sum()*1e3/mm
            # 最終コマ→0コマ直後も含める
            n+=mot(X)[2*T:2*T+min(30,edges[1])].sum()*1e3/mm
            out.setdefault(k,[]).append((o,n))
    res[i]=out
    print(i,lab[i]); 
    for k,v in out.items(): print('   ',k,' '.join(f'r{q}: 消える{a:+7.1f} 出る{c:+7.1f}' for q,(a,c) in zip((.8,.55),v)))
