import numpy as np,glob
L=[l.split('|') for l in np.load('data/analysis/tiles/f5_stim.npz')['label']];fs=sorted(glob.glob('data/analysis/tiles/f5/*.npz'));ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);m=np.array([float(l[3]) for l in L]);H=list(dict.fromkeys(l[0] for l in L));print('網',len(fs))
def sg(p): z=np.load(p);P=DD@z['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);return m*(z['A']*P[0]).sum(1)
V=np.stack([sg(p) for p in fs]);g=lambda h,c:V[:,[i for i,l in enumerate(L) if l[0]==h and l[1]==c]].mean(1);b=np.max([abs(g(h,'なし')) for h in H],0)
for h in H: print(f'{int(h)*5:3d}ms ふつう {np.median(g(h,"なし")/b):+.3f} 反転 {np.median(g(h,"全体")/b):+.4f} 前 {(g(h,"全体")>0).mean():.2f}')
a=np.array([[g(h,c) for h in H] for c in ('なし','全体')]).argmax(1);ms=np.array([int(h)*5 for h in H]);print('いちばん強い一歩(中央) ふつう',np.median(ms[a[0]]),'反転',np.median(ms[a[1]]),'反転のほうが遅い網',(a[1]>a[0]).mean().round(2),'同じ',(a[1]==a[0]).mean().round(2))
