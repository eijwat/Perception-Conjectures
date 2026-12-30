import numpy as np,glob,os,sys
d=sys.argv[1];L=[l.split('|') for l in np.load('data/analysis/tiles/flip2_stim.npz')['label']];fs=sorted(glob.glob(f'data/analysis/tiles/{d}/*.npz'));ang=np.radians(np.arange(6)*60+10);DD=np.stack([np.cos(ang),np.sin(ang)]);m=np.array([float(l[3]) for l in L])
def sg(p,k): z=np.load(p);P=DD@z['P'];P=P/np.maximum(np.linalg.norm(P,axis=0),1e-9);return m*(z['A'][:,k]*P[0,k]).sum(1)
print('網',len(fs));HH='1 2 3 4 6'.split()
for nm,k in (('T4+T5',slice(0,8)),('T4',slice(0,4)),('T5',slice(4,8))):
    V=np.stack([sg(p,k) for p in fs]);g=lambda H,c:V[:,[i for i,l in enumerate(L) if l[0]==H and l[1]==c]].mean(1);b=np.max([abs(g(H,'なし')) for H in HH],0);ok=b>1e-3
    for H in HH: print(nm,f'一歩{int(H)*20:3d}ms 網{ok.sum()}',*[f'{c} {np.median((g(H,c)/b)[ok]):+.3f} (正{(g(H,c)[ok]>0).mean():.2f})' for c in ('なし','毎回','全体')],'四分位',np.quantile((g(H,'全体')/b)[ok],[.25,.75]).round(3))
