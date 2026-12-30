import sys;sys.path.insert(0,'analysis/same')
from fv import *
N=382;Y,X=np.mgrid[:N,:N]-(N-1)/2;B=[0,64,255,192];ims=[];lab=[]
def ad(n,im): ims.append(im);lab.append(n)
for ph in (0,1/3,2/3):
    for k,s in (('+',B*12),('-',B[::-1]*12)): ad(f'蛇12|{k}|{ph:.2f}',ring(s,1,phase=ph*60))
    for k,s in (('+',B*18),('-',B[::-1]*18)): ad(f'蛇18|{k}|{ph:.2f}',ring(s,1,phase=ph*40))
    for C in (48,207):
        for k,s in (('+',[0,C,255]*24),('-',[255,C,0]*24)): ad(f'三段{C}|{k}|{ph:.2f}',ring(s,1,phase=ph*15))
for a in range(0,360,60):                         # のこぎり。周期 78画素(6柱)。明るさが a の向きに増える
    t=np.radians(a+10)
    for ph in (0,.25,.5,.75): ad(f'鋸|{a+10}|{ph}',((X*np.cos(t)+Y*np.sin(t))/78+ph)%1)
R=render(ims).reshape(len(ims),1,721).expand(-1,30,-1).numpy();D=np.load('data/analysis/func/stim.npz');nm=list(D['names']);o=[]
for n in ('speed2','speed4','speed0.25','speed1','con0.05','con0.2'): o.append(D['X'][nm.index(n)][:,:30]);lab+=[f'{n}|{k*60+10}|0' for k in range(6)]
Xx=np.concatenate([R,*o]).astype('f4');np.savez('data/analysis/silence/s3_stim.npz',X=Xx,label=lab,rc=np.load('data/analysis/func/flip_000.npz')['rc']);print(Xx.shape)
