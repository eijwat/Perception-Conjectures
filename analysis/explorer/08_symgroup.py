"""局所の対称性: 主軸方向の反転(P1)・直交方向の反転(P2)・180度回転(R)・並進(I) × 明暗そのまま(+)/明暗反転(-)。
 各小片(64px)を変換し、周囲144pxの窓の中でいちばん合う場所の正規化相関をとる。1=その対称をもつ。引数: shard nshard [procs]"""
import importlib,warnings; warnings.filterwarnings('ignore')
from common import *
f2=importlib.import_module('02_features'); from scipy import ndimage as nd
from skimage.feature import match_template
X,S,m=f2.X,f2.S,f2.m
T,Wn=int(os.environ.get('SG_T',64)),int(os.environ.get('SG_W',144)) # 頑健性の確認で変える
yy,xx=np.mgrid[:Wn,:Wn]-(Wn-1)/2
def one(L,rng,nt=8):
    H,W=L.shape; Q=nd.gaussian_filter(L,1)-nd.gaussian_filter(L,24); gx,gy=f2.gr(L,1.0)
    R=int(Wn/2*1.0); c=[(y,x) for y in range(R,H-R+1,24) for x in range(R,W-R+1,24)]
    if not c: return None
    c=[c[k] for k in rng.permutation(len(c))]; out=[]
    for y,x in c:
        if len(out)>=nt: break
        a,b=gx[y-T//2:y+T//2,x-T//2:x+T//2],gy[y-T//2:y+T//2,x-T//2:x+T//2]; e=(a*a+b*b).mean()
        if e<.3: continue
        A,B=(a*a-b*b).mean(),2*(a*b).mean(); th=.5*np.arctan2(B,A); cs,sn=np.cos(th),np.sin(th)
        w=nd.map_coordinates(Q,[y+xx*sn+yy*cs,x+xx*cs-yy*sn],order=1,mode='reflect').astype(np.float32); o0=(Wn-T)//2; p=w[o0:o0+T,o0:o0+T]
        if p.std()<2: continue
        r=[np.hypot(A,B)/e]
        for g in(p,p[:,::-1],p[::-1],p[::-1,::-1]):
            z=match_template(w,g); 
            if g is p: z=z.copy(); cc=o0; z[cc-5:cc+6,cc-5:cc+6]=0
            r+= [z.max(),-z.min()]
        out.append(r)
    return np.array(out) if len(out)>=3 else None
N_=['coh','Ip','Im','P1p','P1m','P2p','P2m','Rp','Rm']
def job(i):
    H,W=S[i]; o=dict(i=i)
    if min(H,W)<170: return o
    L=f2.lab(np.array(X[i,:H,:W])); L=[z.astype(np.float32) for z in L[1:]]; y0,y1,x0,x1,_=f2.trim(*L); L=L[0][y0:y1,x0:x1]; 
    r=one(L,np.random.RandomState(i)); 
    if r is not None: o.update(zip(N_,np.median(r,0))); o['np']=len(r); o['inv']=float(np.median(r[:,[2,4,6,8]].max(1))); o['mir']=float(np.median(r[:,[3,5]].max(1)))
    return o
if __name__=='__main__':
    import sys; os.nice(10); from multiprocessing import Pool
    sh,ns=int(sys.argv[1]),int(sys.argv[2])
    with Pool(int(sys.argv[3]) if len(sys.argv)>3 else 2) as P: R=P.map(job,[k for k in range(sh,len(m),ns) if m.grp[k]!='trick' and m.frames[k]<=1],chunksize=20)
    pd.DataFrame(R).to_csv(OUT+('symg' if T==64 else f'symT{T}')+f'_{sh:02d}.csv',index=False); print(sh,len(R))
