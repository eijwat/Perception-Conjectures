"""細胞を止める試しに使う図: pairs の92本 + 蛇・鏡・交互(組12、位相3) + 速さ2と速さ4(各6)。速さは30コマまでで、後は最後の絵でうめる。"""
import sys;sys.path.insert(0,'analysis/same')
from fv import *
Z=np.load('data/analysis/pairs/stim.npz');B=[0,64,255,192];N=12;ims=[];lab=[]
for ph in (0,1/3,2/3):
    for k,s in (('蛇',B*N),('鏡',B[::-1]*N),('交互',(B+B[::-1])*(N//2))): ims.append(ring(s,1,phase=ph*60));lab.append(f'disk|{k}|{ph:.2f}')
a=render(ims).reshape(9,1,721).expand(-1,50,-1).numpy();D=np.load('data/analysis/func/stim.npz');nm=list(D['names']);o=[]
for n in ('speed2','speed4'):
    x=D['X'][nm.index(n)];o.append(np.concatenate([x,np.repeat(x[:,-1:],18,1)],1));lab+=[f'{n}|{k*60+10}|0' for k in range(6)]
X=np.concatenate([Z['X'],a,*o]).astype('f4');np.savez('data/analysis/silence/stim.npz',X=X,label=list(Z['label'])+lab);print(X.shape)
