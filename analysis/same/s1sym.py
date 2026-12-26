import numpy as np,glob
import sys;lo,hi=(int(x) for x in sys.argv[1:3]) if len(sys.argv)>2 else (0,50)
D=[np.load(f) for f in sorted(glob.glob('data/analysis/same1/n*.npz'))[lo:hi]];nm=list(D[0]['names']);F=np.stack([d['flow'] for d in D]).astype(float);n=len(F);F-=F[:,:1];F[:,:,1]*=-1
dy,dx=np.load('data/analysis/same1/rc.npy').T;r=np.hypot(dx,dy);m=(r>=.14*r.max())&(r<=.98*r.max());th=np.arctan2(dy,dx);e=(dx/np.maximum(r,1),dy/np.maximum(r,1))
Cs=[16,48,80,128,175,207,239];o=[nm.index(f'ring{c}o') for c in Cs];q=[nm.index(f'ring{c}m') for c in Cs]
rad=F[:,:,0]*e[0]+F[:,:,1]*e[1];tan=-F[:,:,0]*e[1]+F[:,:,1]*e[0]
M={'回転':(tan,1+0*th),'広がり':(rad,1+0*th),'右へ':(F[:,:,0],1+0*th),'下へ':(F[:,:,1],1+0*th)}
for k in range(1,7):
    for a,f in (('c',np.cos),('s',np.sin)): M[f'接{k}{a}']=(tan,f(k*th));M[f'放{k}{a}']=(rad,f(k*th))
iu=np.triu_indices(n,1);print('網',n)
for lab,sg in (('左右の差',-1),('左右の和',1)):
    R=[]
    for k,(X,w) in M.items():
        c=((X[:,o]+sg*X[:,q])/2*w)[:,:,m].mean(-1);raw=c.copy();c=c-c.mean(1,keepdims=True);z=c/np.linalg.norm(c,axis=1,keepdims=True);cc=np.mean((z@z.T)[iu])
        R.append((cc,k,(np.abs(raw.mean(0))/raw.std(0)).mean(),np.sqrt((c**2).mean())))
    R.sort(reverse=True);print(lab,'上位(曲線の一致, 平均÷ばらつき, 大きさ):',' '.join(f'{k}:{c:.2f}/{s:.2f}/{a:.4f}' for c,k,s,a in R[:9]),'| 残りの中央値',round(np.median([x[0] for x in R]),3))
