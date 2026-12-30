import numpy as np,glob
Z=[np.load(q) for q in sorted(glob.glob('data/analysis/func/flip_*.npz'))];f=np.stack([z['f'] for z in Z]);c=Z[0]['rc'];dy,dx=c[:,0],c[:,1];r=np.hypot(dx,dy);m=(r>=.35*r.max())&(r<=.98*r.max());th=np.degrees(np.arctan2(dy,dx))%360
t=((f[:,:,0]*-dy-f[:,:,1]*dx)/np.maximum(r,1)).reshape(len(f),2,3,3,-1);q=lambda v:(np.median(v).round(4),'正',int((v>0).sum()))
for a,N in enumerate((18,12)):
    z=t[:,a];sn,mi,al=z[:,:,0],z[:,:,1],z[:,:,2]
    G=((sn-mi)[:,:,m].mean(2)/2).mean(1)                       # 蛇の回転(鏡との差)
    sg=np.stack([1-2*((((th-p*720/N)%360)//(360/N)).astype(int)%2) for p in (0,1/3,2/3)])   # 組の向き
    loc=(al*sg)[:,:,m].mean(2).mean(1);al0=al[:,:,m].mean(2).mean(1)
    L=lambda v:abs(v[:,:,m]).mean((1,2));s=(L(sn)+L(mi))/2
    print('組',N,'網',len(f),'| 蛇の回転',*q(G),'| 交互: 輪の回転',*q(al0),'組の中の動き',*q(loc),'| 局所の大きさ 蛇',np.median(s).round(4),'交互',np.median(L(al)).round(4),'交互/蛇',np.quantile(L(al)/s,[.25,.5,.75]).round(2),'| |回転| の比 交互/蛇',np.median(abs(al0)/abs(G)).round(2),'組の中/蛇',np.median(loc/G).round(2))
