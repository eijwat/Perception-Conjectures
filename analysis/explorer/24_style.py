"""描き方: inv(21_mirror_all, step2)と同じ小片の周り144px窓で、少ない側の面積 f と太さの比 w を測る"""
import sys; sys.argv=['21','2']
import importlib,glob
from common import *
b=importlib.import_module('21_mirror_all'); f2,X,S,nd=b.f2,b.X,b.S,b.nd
from skimage.filters import threshold_otsu
st,T,Wn=b.st,b.T,b.Wn
def width(M):
    e=(M[1:]!=M[:-1]).sum()+(M[:,1:]!=M[:,:-1]).sum(); return 2*M.sum()/max(e*np.pi/4,1)
def job(i):
    H,W=S[i]; L,a,bb=[z.astype(np.float32) for z in f2.lab(np.array(X[i,:H,:W]))[1:]]; y0,y1,x0,x1,_=f2.trim(L,a,bb); L=L[y0:y1,x0:x1]; H,W=L.shape
    rng=np.random.RandomState(i); Q=nd.gaussian_filter(L,.75*st)-nd.gaussian_filter(L,12*st); g=nd.gaussian_gradient_magnitude(L,1.0)**2; R=Wn*st//2+1; h=T*st//2
    c=[(y,x) for y in range(R,H-R+1,10*st) for x in range(R,W-R+1,10*st)]; o=[]
    for y,x in [c[k] for k in rng.permutation(len(c))]:
        if len(o)>=7: break
        if g[y-h:y+h,x-h:x+h].mean()<.3: continue
        w=nd.map_coordinates(Q,[y+b.wv,x+b.wu],order=1).astype(np.float32); q=(Wn-T)//2
        if w[q:q+T,q:q+T].std()<2: continue
        P=L[y-72:y+72,x-72:x+72]; lo,hi=np.percentile(P,[1,99])
        if hi-lo<1: continue
        M=P>threshold_otsu(P); f=M.mean(); m=M if f<=.5 else ~M; o.append((min(f,1-f),width(m)/max(width(~m),1e-6),f<=.5))
    return dict(i=i,np2=len(o),**(dict(zip(('f','w','light_min'),np.median(np.array(o,float),0))) if o else {}))
if __name__=='__main__':
    os.nice(10); import multiprocessing as mp
    ids=pd.concat([pd.read_csv(f) for f in sorted(glob.glob(OUT+'mir2_*.csv'))]); ids=ids[ids.inv.notna()].i.tolist()
    with mp.get_context('fork').Pool(4) as P: R=P.map(job,ids,chunksize=16)
    pd.DataFrame(R).to_csv(OUT+'style.csv',index=False); print(len(R))
