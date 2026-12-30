import numpy as np,glob,os
L=[l.split('|') for l in np.load('data/analysis/tiles/g5_stim.npz')['label']];ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);m=np.array([float(l[3]) for l in L]);H=['4','8','12','16'];N=sorted(set(os.path.basename(p) for p in glob.glob('data/analysis/tiles/g5/*.npz'))&set(os.path.basename(p) for p in glob.glob('data/analysis/tiles/g20/*.npz')));print('網',len(N))
def sg(p): z=np.load(p);P=DD@z['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);return m*(z['A']*P[0]).sum(1)
for d in ('g20','g5'):
    V=np.stack([sg(f'data/analysis/tiles/{d}/{q}') for q in N]);g=lambda h,c,s=None:V[:,[i for i,l in enumerate(L) if l[0]==h and l[1]==c and (s is None or l[2]==s)]].mean(1);b=np.max([abs(g(h,'なし')) for h in H],0)
    for h in H:
        t=np.array([np.median(g(h,'全体',str(s))/b) for s in range(8)]);print(d,f'{int(h)*5}ms ふつう {np.median(g(h,"なし")/b):+.3f} 反転 {np.median(g(h,"全体")/b):+.4f} 前 {(g(h,"全体")>0).mean():.2f} | 縞ごと {t.round(3)} 平均±誤差 {t.mean():+.3f}±{t.std(ddof=1)/8**.5:.3f}')
