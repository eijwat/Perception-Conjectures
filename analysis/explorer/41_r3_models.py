"""第3回の続き。2b ブルドン: 光学のぼけ→圧縮→受容野のぼけ(光滲の標準形) 3 謎のファイ: 運動エネルギー 4 橙と緑の輪: 輝度だけの遅れの模型 5 逆説的なコーンスウィート: DoG/ODOG"""
import sys,numpy as np; sys.path.insert(0,'/home/deephp/Claude/Perception-Conjectures')
import importlib; from scipy.ndimage import gaussian_filter as G
import warnings; warnings.filterwarnings('ignore')
from tools.models import motion as M, brightness as B
from tools.stimuli import Stimulus
R=8
def bour(pol,so,sr,comp,half=8.,L=40.,bgw=1.,dk=.01):
    n=int(120*R); c=n/2; y,x=np.mgrid[:n,:n]-c+.5; h=abs(x)*np.tan(np.radians(half)); m=(y>0)&(y<h)&(abs(x)<L*R); z=np.where(m if pol=='白' else ~m,bgw,dk)
    z=G(z,so*R); z=dict(線形=z,対数=np.log(z+.02),飽和=z/(z+.1))[comp]; z=G(z,sr*R); o=[]
    for u in(2,4,8,16,30):
        v=z[int(c-8*R):int(c+8*R),int(c+u*R)]; g=np.gradient(v)*(1 if pol=='白' else -1); g[int(8*R+(u*np.tan(np.radians(half))/2+.5)*R):]=-9; o.append((np.argmax(g)-8*R)/R)
    return np.array(o)
print('2b ブルドン 真っすぐな辺のずれ(px, 負=外=報告の凸の向き)。最後=接点側(4px)−端(30px)')
for so,sr in((.7,1.),(1.5,1.),(1.5,2.)):
    for comp in('線形','対数','飽和'):
        for pol in('黒','白'): o=bour(pol,so,sr,comp); print(f'  光学{so} 受容野{sr} {comp} 図={pol}',np.round(o,2),round(o[1]-o[-1],2))
# 3 リングの動き: 円周を一次元の並進に開いた図。1歩1.5度・50ms(元のgif)、縞の細かさは複数
def seq(kind,n=20):
    p=[];q=[]
    for k in range(n):
        if kind=='謎(同極性で動く)': p.append((k+1)//2*2); q.append([1,1,-1,-1][k%4])      # 訂正: 初版は極性の列を1枚ずらし、反転時に動く図になっていた。gifの実測: 同極性の間に3度、反転の間は0度
        if kind=='逆ファイ(反転時に動く)': p.append(k//2*2); q.append([1,1,-1,-1][k%4])
        if kind=='極性固定・2枚ごと': p.append(k//2*2); q.append(1)
        if kind=='極性固定・毎枚': p.append(k); q.append(1)
    return p,q
rng=np.random.RandomState(0); ppd=20
def movie(kind,step=.075,rep=6,n=20): # step deg/frame, 120Hz で50ms
    W,H=120,40; x=np.arange(-W*2,W*4)/ppd; xs=np.arange(0,18,.75)-4; o=[]; p,q=seq(kind,n)
    for pp,qq in zip(p,q):
        X=np.arange(W)/ppd; z=sum(np.exp(-.5*((X-a-pp*step)/.1)**2) for a in xs); o+= [np.repeat((.5+.4*qq*z)[None],H,0)]*rep
    return np.array(o)
print('3 動きの向きの指標(＋=実際の向き) 空間周波数ごと')
for kind in('謎(同極性で動く)','逆ファイ(反転時に動く)','極性固定・2枚ごと','極性固定・毎枚'):
    f=movie(kind); r=[]
    for sf in(.7,1.33,2.,3.):
        a,b=M.motion_energy(f,ppd,120.,0.,sf=sf); a,b=a[40:].mean(),b[40:].mean(); r.append((round((a-b)/(a+b),2),float(f'{a-b:.2g}')))
    print('  ',kind,r)
# 5
P=40; W=int(12*P); x=np.arange(W)/P; L=np.ones(W); per=4.
for k in range(4):
    for e,amp in((k*per,.35),(k*per+2,.7)): pass
# 図13484: Aは両端が少し暗い、Bは両端が大きく暗い。区切りごとに交互
prof=np.ones(W)
for k in range(6):
    a=k*2.; dep=.35 if k%2==0 else .75; d=np.minimum(x-a,a+2-x); m=(x>=a)&(x<a+2); prof[m]=1-dep*np.exp(-.5*(d[m]/.15)**2)
im=np.repeat(prof[None],int(6*P),0)
for nm,f in(('DoG',lambda:B.dog(im,P)),('ODOG',lambda:B.odog(im,P))):
    z=f(); r=z[z.shape[0]//2]; print('5 コーンスウィート',nm,'A中心',round(float(r[int(5*P)]),3),'B中心',round(float(r[int(7*P)]),3),'(報告 A<B)')
