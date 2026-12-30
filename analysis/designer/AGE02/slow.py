"""AGE02: 1/4の速さの映像を作る。引数: 受け持ち番号 受け持ち数。最後に `slow.py join` で一つにまとめる。
もとの絵 j と j+1 の間に3枚を、正解の流れで絵をずらして作り、目の粒(721)に描き直す。
コマの約束はもとの FlyVis と同じ: 絵 j+1 に、j→j+1 の流れ(置き場所は絵 j)が対応する。遅い映像では 1/4 ずつ進み、流れも 1/4。
出力 data/analysis/age02/clips.npz(もとの映像 a_<名前>_{lum,flow} と遅い映像 s_<名前>_{lum,flow})。Sintel は再配布しない。"""
import sys,io,zipfile,glob,os,time,numpy as np,torch
from PIL import Image
from scipy.ndimage import map_coordinates
from flyvis.datasets.rendering import BoxEye
from flyvis.datasets.rendering.utils import split
Q=4;OUT='data/analysis/age02/';Z='data/literature/sintel/MPI-Sintel-complete.zip'
def rd(z,s):
    """絵(枚,436,1024)、流れ(枚-1,2,..; x右 y下の画素)、j で見えて j+1 で隠れる所"""
    f=lambda d,e:sorted(x for x in z.namelist() if x.startswith(f'training/{d}/{s}/') and x.endswith(e))
    I=np.stack([np.float32(Image.open(io.BytesIO(z.read(x))).convert('L'))/255 for x in f('final','.png')])
    F=np.stack([np.frombuffer(z.read(x),np.float32,436*1024*2,12).reshape(436,1024,2).transpose(2,0,1) for x in f('flow','.flo')])
    O=np.stack([np.array(Image.open(io.BytesIO(z.read(x))).convert('L'))>127 for x in f('occlusions','.png')]);return I,F,O
Y,X=np.mgrid[:436,:1024].astype(np.float32)
def splat(F,O,t):
    """絵 j の流れを時刻 t の場所へ運ぶ。重なりは、隠れない画素を先に、次に速い方を手前に。返り値: 流れ、隠れる画素か、埋めた所か"""
    y=Y+t*F[1];x=X+t*F[0];pr=np.hypot(*F)+1e4*(~O);o=np.argsort(pr.ravel(),kind='stable')
    G=np.zeros((2,436*1024),np.float32);C=np.zeros(436*1024,bool);B=np.full(436*1024,-1.,np.float32);fy,fx=np.floor(y),np.floor(x)
    for d in (0,1):          # 2巡目は、中心に近い置き場所を優先して上書き
        for a,b in ((0,0),(0,1),(1,0),(1,1)):
            yy=(fy+a).ravel()[o].astype(int);xx=(fx+b).ravel()[o].astype(int);ok=(yy>=0)&(yy<436)&(xx>=0)&(xx<1024);ii=yy[ok]*1024+xx[ok];s=o[ok];p=pr.ravel()[s]
            if d==0: np.maximum.at(B,ii,p.astype(np.float32))
            else: w=p>=B[ii]-1.;ii,s=ii[w],s[w];G[:,ii]=F.reshape(2,-1)[:,s];C[ii]=O.ravel()[s]
    return G.reshape(2,436,1024),C.reshape(436,1024),(B<0).reshape(436,1024)
def near(ok,ax,rev):
    """各画素から ax の向きに、いちばん近い ok な画素の番号(無ければ -1)"""
    n=ok.shape[ax];i=np.arange(n).reshape((-1,1) if ax==0 else (1,-1));a=np.where(ok,i,-1)
    if rev: a=np.where(ok,i,n);a=np.flip(np.minimum.accumulate(np.flip(a,ax),ax),ax);return np.where(a==n,-1,a)
    return np.maximum.accumulate(a,ax)
def fill(G,hole,hole1,t):
    """穴(j では見えず、手前の物がどいて現れる所)の流れを、上下左右の近い画素から選ぶ。
    本当に現れる所なら、その流れで進んだ先は j+1 でも「j から来た画素のない所」のはず。そうなる候補を先に、次に近い候補を採る。"""
    h=np.argwhere(hole);yy,xx=h.T;best=np.full(len(h),1e9);R=np.zeros((2,len(h)),np.float32)
    for ax in (0,1):
        for rev in (0,1):
            i=near(~hole,ax,rev)[yy,xx];ok=i>=0;sy,sx=(i,xx) if ax==0 else (yy,i);f=G[:,sy,sx];d=abs(i-(yy if ax==0 else xx)).astype(float)
            ly=np.clip(np.round(yy+(1-t)*f[1]),0,435).astype(int);lx=np.clip(np.round(xx+(1-t)*f[0]),0,1023).astype(int);c=np.where(ok,d+2000*(~hole1[ly,lx]),1e8);w=c<best;best[w]=c[w];R[:,w]=f[:,w]
    G[:,yy,xx]=R;return G
smp=lambda I,y,x:map_coordinates(I,[y,x],order=1,mode='nearest')
def mid(I0,I1,F,O,t,hole1=None):
    hole1=splat(F,O,1.)[2] if hole1 is None else hole1;G,C,hole=splat(F,O,t);G=fill(G,hole,hole1,t);y0,x0=Y-t*G[1],X-t*G[0];y1,x1=Y+(1-t)*G[1],X+(1-t)*G[0];inn=lambda y,x:(y>=0)&(y<=435)&(x>=0)&(x<=1023)
    a,b=smp(I0,y0,x0),smp(I1,y1,x1);v0=inn(y0,x0)&~hole;v1=inn(y1,x1)&~C
    w=np.where(v0&v1,t,np.where(v1,1.,np.where(v0,0.,t)));return (1-w)*a+w*b,G,hole,C
EYE=BoxEye(15,13);W0=int(EYE.min_frame_size[1])+26
def hexr(A,ft='mean'): return EYE(split(torch.tensor(np.asarray(A,np.float32)),W0,3,.7),ftype=ft).cpu().numpy()   # (3,コマ,1,721)
SG=np.array([1,-1],np.float32)[None,:,None,None]/436
def hflow(F): f=np.asarray(F)*SG;return np.concatenate([hexr(f[:,0],'sum'),hexr(f[:,1],'sum')],2)
def one(z,s):
    I,F,O=rd(z,s);L=[];FL=[];q=[]
    for j in range(len(F)):
        g=F[j];h1=splat(F[j],O[j],1.)[2]                                  # 流れの置き場所は、もとと同じく「一つ前の絵」の時刻
        for k in range(1,Q+1):
            FL.append(g/Q)
            if k<Q: m,G_,h,c=mid(I[j],I[j+1],F[j],O[j],k/Q,h1);g=G_;L.append(m);q.append((h[:,154:870].mean(),c[:,154:870].mean()))
            else: L.append(I[j+1])
    return dict(a_lum=hexr(I[1:]),a_flow=hflow(F),s_lum=hexr(L),s_flow=hflow(FL),q=np.array(q))
if __name__=='__main__':
    torch.set_num_threads(1);z=zipfile.ZipFile(Z);S=sorted({x.split('/')[2] for x in z.namelist() if x.startswith('training/final/') and x.endswith('.png')})
    if sys.argv[1]=='join':
        D={}
        for s in S:
            d=np.load(f'{OUT}part_{s}.npz')
            for j in range(3):
                for c in 'as':
                    for v in ('lum','flow'): D[f'{c}_{s}_{j}_{v}']=d[f'{c}_{v}'][j]
        np.savez(OUT+'clips.npz',scenes=np.array(S),**D);print(len(D))
    else:
        w,n=map(int,sys.argv[1:3])
        for s in S[w::n]:
            t=time.time();np.savez(f'{OUT}part_{s}.npz',**one(z,s));print(s,round(time.time()-t),flush=True)
