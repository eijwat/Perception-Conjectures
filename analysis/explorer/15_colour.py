"""色: 色相の割合(彩度で重み, 30度きざみ, Lab)、明るさと青黄・赤緑の結びつき。族ごと・掲載元ごと。sRGBの一様乱数色を対照に"""
import importlib
from common import *
F=importlib.import_module('10_families'); f2=importlib.import_module('02_features'); d=F.data(); H=[f'h{k}' for k in range(12)]
rng=np.random.RandomState(0); u=rng.randint(0,256,(1,200000,3)).astype(np.uint8); _,L,a,b=f2.lab(u); c=np.hypot(a,b); hu=np.arctan2(b,a)
names=['-180','-150','-120','-90(青)','-60','-30','0(赤紫)','30(赤)','60','90(黄)','120','150']
print('乱数色'.ljust(20),'      ',*[f'{x*100:4.0f}' for x in np.histogram(hu,12,(-np.pi,np.pi),weights=c)[0]/c.sum()],f'rLa {np.corrcoef(L[0],a[0])[0,1]:.2f} rLb {np.corrcoef(L[0],b[0])[0,1]:.2f}'); print(' '*28,*names)
x=d[d.chroma>10]
for s in ['not','trick']+list(x[x.grp=='illusion'].fam.value_counts().index):
    for K in(0,1):
        y=x[(x.K==K)&((x.grp==s) if s in('not','trick') else (x.fam==s)&(x.grp=='illusion'))]
        if len(y)<25: continue
        g=y.groupby('page')[H+['rLa','rLb','rab','equil','gcos_La','gcos_Lb']].mean()
        print(f'{s or "(名なし)":20s}{"K" if K else "n"} {len(y):4d}',*[f'{v*100:4.0f}' for v in g[H].mean()],f'rLa {g.rLa.mean():+.2f}±{1.96*g.rLa.std()/len(g)**.5:.2f} rLb {g.rLb.mean():+.2f}±{1.96*g.rLb.std()/len(g)**.5:.2f} equil {g.equil.median():.2f} gLa {g.gcos_La.mean():+.2f} gLb {g.gcos_Lb.mean():+.2f}')
