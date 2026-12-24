"""g6 の答えが、画面のガンマと赤の明るさの重みを変えても同じ向きかを見る(消える時の回転信号。+は時計回り)。"""
import re
src=open('/home/deephp/Claude/Perception-Conjectures/analysis/gaze/g6_fade.py').read().split('res={}')[0]
exec(src)
want={20578:-1,20579:0,20580:-1,20581:1,20582:-1,20583:-1,20585:1,20586:1,20587:1,20588:-1}
PR={}
for i in lab:
    dk,r=db.execute("select i.disk,i.rel_path from images i join items t on t.image_sha256=i.sha256 where t.id=?",(i,)).fetchone()
    im=Image.open(f'/run/media/deephp/{dk}/illusions/{r}');F=[];D=[]
    for f in range(im.n_frames): im.seek(f);F.append(np.array(im.convert('RGB')).astype(float));D.append(im.info['duration'])
    b=int(np.argmin([f.std((0,1)).sum() for f in F]))
    g=(np.abs(F[0]-153).sum(-1)>60)[:300,:300];ys,xs=np.nonzero(g);cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;rad=(xs.max()-xs.min())/2
    P=[prof(f,cx,cy,rad*.8) for f in F]
    PR[i]=(np.concatenate([np.repeat(p[None],d//DT,0) for p,d in zip(P,D)]*2),D,b)
print('記述(消える時)',{lab[i]:want[i] for i in lab})
for comp in (0,1):
  for gam in (1.8,2.2,2.6):
    for wr in (.10,.15,.21,.30):
      row=[]
      for i,(Ps,D,b) in PR.items():
        L=(Ps/255)**gam; Y=wr*L[...,0]+(.93-wr)*L[...,1]+.07*L[...,2]
        X=np.log(Y+.02) if comp else Y
        m=mot(X); T=sum(D)//DT; e=np.cumsum([0]+D)//DT
        mm=np.abs(X-X.mean(1,keepdims=True)).max()**2*X.shape[1]
        row.append(m[T+e[1]:T+e[b]+40].sum()*1e3/mm)
      ok=sum(np.sign(v)==want[i] for i,v in zip(PR,row) if want[i])
      print('圧縮' if comp else '線形',gam,wr,' '.join(f'{lab[i][:3]}{v:+6.0f}' for i,v in zip(PR,row)),f'一致{ok}/9')
