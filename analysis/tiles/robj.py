import numpy as np,glob
L=[l.split('|') for l in np.load('data/analysis/tiles/rob_stim.npz')['label']];fs=sorted(glob.glob('data/analysis/tiles/rob/*.npz'));ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);m=np.array([float(l[4]) for l in L]);print('網',len(fs))
def sg(p): z=np.load(p);P=DD@z['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);return m*(z['A']*P[0]).sum(1)
V=np.stack([sg(p) for p in fs]);g=lambda v,H,c:V[:,[i for i,l in enumerate(L) if l[:3]==[v,H,c]]].mean(1)
for v in dict.fromkeys(l[0] for l in L):
    b=np.max([abs(g(v,H,'なし')) for H in '12346'],0);print(v,' | '.join(f"{int(H)*20}ms ふつう {np.median(g(v,H,'なし')/b):+.2f} 反転 {np.median(g(v,H,'全体')/b):+.3f} 前 {(g(v,H,'全体')>0).mean():.2f}" for H in '12346'))
