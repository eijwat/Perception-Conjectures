"""謎のファイ: 作者の gif(読むだけ)の輪を、円周にそって開き、運動エネルギーで向きを計算。速さの三つの読み取りも比べる。
配置(3列2行): 左上=同じ極性で動く(報告: 速い)、左下=反転時に動く、中=極性固定2枚ごと、右=極性固定毎枚"""
import sys,sqlite3,numpy as np,warnings; warnings.filterwarnings('ignore'); sys.path.insert(0,'/home/deephp/Claude/Perception-Conjectures')
from PIL import Image; from scipy.ndimage import map_coordinates as mc; from tools.models import motion as M
c=sqlite3.connect('file:/home/deephp/Claude/illusions/work/illusions.db?mode=ro',uri=True); d,p=c.execute("select m.disk,m.rel_path from items i join images m on m.sha256=i.image_sha256 where i.id=20645").fetchone()
im=Image.open(f'/run/media/deephp/{d}/illusions/{p}'); F=[]
for k in range(im.n_frames): im.seek(k); F.append(np.array(im.convert('L'),float)/255)
F=np.array(F); H,W=F.shape[1:]; names={(0,0):'左上 謎のファイ',(1,0):'左下 逆ファイ',(0,1):'中 固定2枚ごと(黒)',(1,1):'中 固定2枚ごと(白)',(0,2):'右 固定毎枚(黒)',(1,2):'右 固定毎枚(白)'}
bgv=np.median(F[0]); res={}
for (r,q),nm in names.items():
    y0,y1,x0,x1=r*H//2,(r+1)*H//2,q*W//3,(q+1)*W//3; V=F[:,y0:y1,x0:x1]; act=V.std(0)>.02; yy,xx=np.nonzero(act); cy,cx=(yy.min()+yy.max())/2,(xx.min()+xx.max())/2; ro=max(np.ptp(yy),np.ptp(xx))/2
    n=720; th=np.linspace(0,2*np.pi,n,endpoint=False); rr=np.linspace(ro*.3,ro,24); U=np.array([mc(v,[cy-rr[:,None]*np.sin(th),cx+rr[:,None]*np.cos(th)],order=1) for v in V]) # 右=反時計回り
    A=np.concatenate([U,U,U]); A=np.concatenate([A[:,:,-120:],A,A[:,:,:120]],2)
    ppd=20.; A=np.repeat(A,6,0) # 50ms=6枚(120Hz)
    out=[]
    for sf in(.5,1.,2.,3.):
        a,b=M.motion_energy(A[:,::2],ppd,120.,0.,sf=sf); a,b=a[60:].mean(),b[60:].mean(); out.append(round(float((a-b)/(a+b)),2))
    # 二次(符号を捨てる): |輝度−地|
    S=np.abs(A-np.median(A)); o2=[]
    for sf in(.5,1.,2.,3.):
        a,b=M.motion_energy(S[:,::2],ppd,120.,0.,sf=sf); a,b=a[60:].mean(),b[60:].mean(); o2.append(round(float((a-b)/(a+b)),2))
    tf=float((np.diff(U,axis=0)**2).mean()); print(f'{nm} 半径{ro:.0f}px 一次{out} 二次{o2} 時間の変化量{tf:.4f}')
