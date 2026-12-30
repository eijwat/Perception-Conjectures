import numpy as np,glob,os;from scipy.stats import spearmanr
rc=np.load('data/analysis/silence/s2_stim.npz')['rc'];cy,cx=rc[:,0],rc[:,1];r=np.hypot(cx,cy);M=(r>=.35*r.max())&(r<=.98*r.max())
fs=sorted(glob.glob('data/analysis/func/dt/*.npy'));N=[os.path.basename(p)[:-4] for p in fs];F=np.stack([np.load(p) for p in fs]).astype(float);g1=set(range(4,24))|set(range(44,64));G=np.array(['公開' if q[0]=='p' else '前40' if int(q[1:]) in g1 else '新40' for q in N])
k=F[:,:,:9].reshape(len(N),2,3,3,2,721);t=((-cy*k[...,0,:]-cx*k[...,1,:])/np.maximum(r,1))[...,M].mean(-1);sn=-(t[...,0]-t[...,1]).mean(-1)/2
a=np.radians(np.arange(6)*60+10)[:,None];d=F[:,:,9:].reshape(len(N),2,4,6,2,721);x,y=d[...,0,:],-d[...,1,:];p=(x*np.cos(a)+y*np.sin(a));ac=(p.sum(-1)/np.sqrt((x**2+y**2).sum(-1)*721)).mean(-1);ac=ac[...,:2].mean(-1)
rng=np.random.default_rng(0);print('網',len(N))
for i,h in ((0,'20ms'),(1,'5ms')):
    B=[spearmanr(*(np.stack([sn[b,i],ac[b,i]]))).statistic for b in rng.integers(0,len(N),(2000,len(N)))];print(h,f'蛇×向き {spearmanr(sn[:,i],ac[:,i]).statistic:+.2f} [{np.percentile(B,2.5):.2f},{np.percentile(B,97.5):.2f}]',{g:round(spearmanr(sn[G==g,i],ac[G==g,i]).statistic,2) for g in ('公開','前40','新40')},'蛇 中央',np.median(sn[:,i]).round(4),'正',(sn[:,i]>0).mean().round(2),'向き 中央',np.median(ac[:,i]).round(3))
print('きざみどうし 蛇',spearmanr(sn[:,0],sn[:,1]).statistic.round(3),'向き',spearmanr(ac[:,0],ac[:,1]).statistic.round(3))
