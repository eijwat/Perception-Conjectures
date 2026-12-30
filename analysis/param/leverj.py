"""引数: 組(p n1 か n2)。"""
import numpy as np,glob,os,sys
rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];cy,cx=rc[:,0],rc[:,1];r=np.hypot(cx,cy);M=(r>=.35*r.max())&(r<=.98*r.max());g1=set(range(4,24))|set(range(44,64));lab=lambda q:'p' if q[0]=='p' else 'n1' if int(q[1:]) in g1 else 'n2'
N=[q for q in sorted(os.path.basename(p)[:-4] for p in glob.glob('data/analysis/param/lever/*.npy')) if lab(q) in sys.argv[1:]];G=np.array([lab(q) for q in N]);F=np.stack([np.load(f'data/analysis/param/lever/{q}.npy') for q in N]).astype(float);n,c=F.shape[:2]
k=F[:,:,:9].reshape(n,c,3,3,2,721);t=((-cy*k[...,0,:]-cx*k[...,1,:])/np.maximum(r,1))[...,M].mean(-1);s=-(t[...,0]-t[...,1]).mean(-1)/2;a=np.radians(np.arange(6)*60+10)[:,None];d=F[:,:,9:21].reshape(n,c,2,6,2,721);u,v=d[...,0,:],-d[...,1,:];w=((u*np.cos(a)+v*np.sin(a)).sum(-1)/np.sqrt((u**2+v**2).sum(-1)*721)).mean((-1,-2))
print('網',n)
for j,nm in enumerate(('Tm3','Mi1','Tm1','Tm16','Mi15>Mi4')):
    A,B=1+2*j,2+2*j;ds,dw=s[:,A]-s[:,B],w[:,A]-w[:,B];print(f'{nm:9s}',' | '.join(f'{g}: 蛇+ {(ds[G==g]>0).mean():.2f} 中央比 {np.median(ds[G==g])/np.median(abs(s[G==g,0])):+.2f}  向き+ {(dw[G==g]>0).mean():.2f} 差 {np.median(dw[G==g]):+.4f}  両方+ {((ds>0)&(dw>0))[G==g].mean():.2f}' for g in sys.argv[1:]))
