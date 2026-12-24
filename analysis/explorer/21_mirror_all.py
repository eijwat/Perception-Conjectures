"""対称性の測り直し: 鏡の軸を10度きざみで全部(18本)試す。08 は主軸の2本だけなので、等方的な格子で「鏡が破れている」と誤ることがある。
 並進(I)・180度回転(R)・鏡(M,18軸の最大) × 明暗そのまま(p)/反転(m)。対象は 08 で Ip>=.6 の絵(族つき全部+名なし/not の標本)。引数: step(1|2|3; 小片の幅=32*step px) shard nshard"""
import importlib,sys,glob,warnings; warnings.filterwarnings('ignore')
from common import *
f2=importlib.import_module('02_features'); from scipy import ndimage as nd
from skimage.feature import match_template
X,S,m=f2.X,f2.S,f2.m
st=int(sys.argv[1]) if len(sys.argv)>1 else 2; T,Wn=32,72
v,u=np.mgrid[:T,:T]-(T-1)/2; wv,wu=np.mgrid[:Wn,:Wn]-(Wn-1)/2; u,v,wu,wv=[z*st for z in(u,v,wu,wv)]
def one(L,rng,nt=7):
    H,W=L.shape; Q=nd.gaussian_filter(L,.75*st)-nd.gaussian_filter(L,12*st); g=nd.gaussian_gradient_magnitude(L,1.0)**2; R=Wn*st//2+1
    c=[(y,x) for y in range(R,H-R+1,10*st) for x in range(R,W-R+1,10*st)]; out=[]; h=T*st//2
    for y,x in [c[k] for k in rng.permutation(len(c))]:
        if len(out)>=nt: break
        if g[y-h:y+h,x-h:x+h].mean()<.3: continue
        w=nd.map_coordinates(Q,[y+wv,x+wu],order=1).astype(np.float32); o=(Wn-T)//2; p=w[o:o+T,o:o+T]
        if p.std()<2: continue
        z=match_template(w,p).copy(); k=max(1,5//st); z[o-k:o+k+1,o-k:o+k+1]=0; r=[z.max(),-z.min()]
        z=match_template(w,p[::-1,::-1]); r+=[z.max(),-z.min()]; M=[]
        for a in np.radians(np.arange(0,180,10)):
            c2,s2=np.cos(2*a),np.sin(2*a); q=nd.map_coordinates(Q,[y+s2*u-c2*v,x+c2*u+s2*v],order=1).astype(np.float32); z=match_template(w,q); M.append((z.max(),-z.min()))
        M=np.array(M); r+=[M[:,0].max(),M[:,1].max()]; out.append(r)
    return np.array(out) if len(out)>=3 else None
N_=['Ip','Im','Rp','Rm','Mp','Mm']
def job(i):
    H,W=S[i]; o=dict(i=i); L,a,b=[z.astype(np.float32) for z in f2.lab(np.array(X[i,:H,:W]))[1:]]; y0,y1,x0,x1,_=f2.trim(L,a,b); r=one(L[y0:y1,x0:x1],np.random.RandomState(i))
    if r is not None: o.update(zip(N_,np.median(r,0))); o['np']=len(r); o['dRM']=float(np.median(r[:,2]-r[:,4])); o['dPol']=float(np.median(r[:,[2,4]].max(1)-r[:,[1,3,5]].max(1))); o['inv']=float(np.median(r[:,[1,3,5]].max(1)))
    return o
if __name__=='__main__':
    os.nice(10); from multiprocessing import Pool
    F=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'symg_*.csv'))]).set_index('i'); k=F.index[F.Ip>=.6]; mm=m.loc[k]; rng=np.random.RandomState(0); named=(mm.grp=='illusion')&mm.fam.notna()&(mm.fam!='other')
    pdi=mm.index[named&(mm.fam=='PDI')]; oth=mm.index[named&(mm.fam!='PDI')]; ctl=mm.index[mm.grp=='not']
    ids=np.r_[oth,rng.permutation(pdi)[:500],rng.permutation(ctl)[:500]]; sh,ns=int(sys.argv[2]),int(sys.argv[3]); ids=rng.permutation(ids)[sh::ns]
    with Pool(2) as P: R=P.map(job,ids.tolist(),chunksize=8)
    pd.DataFrame(R).to_csv(OUT+f'mir{st}_{sh:02d}.csv',index=False); print(st,sh,len(R))
