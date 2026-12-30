"""細胞の型を止めた時の、錯視と機能の変わり方。値は網ごとの「止めた − もと」を、網どうしのもとの散らばりではなく、もとの値で割る。"""
import sys,os,glob;sys.path.insert(0,'analysis/pairs')
from measure import *;import measure
SL=[str(x).split('|') for x in np.load('data/analysis/silence/stim.npz')['label']];D='data/analysis/silence/sil/';TY=['—']+open(D+'types.txt').read().split() if os.path.exists(D+'types.txt') else None
def val(f):                                             # f: 図,6,2,721
    F=np.zeros((92,10,2,721));F[:,2:8]=f[:92];I,_,_=one('p00',F=F);o={k:I[k] for k in I}
    g=f[92:101].astype(float).mean(1).reshape(3,3,2,-1);M0=(r>=.35*r.max())&(r<=.98*r.max());t=((-cy*g[:,:,0]-cx*g[:,:,1])/np.maximum(r,1))[:,:,M0].mean(2);o['蛇']=(-(t[:,0]-t[:,1])/2).mean()
    for n,b in (('速2',101),('速4',107)):
        h=f[b:b+6,:4].astype(float).mean(1);a=np.radians(np.arange(6)*60+10)[:,None];x,y=h[:,0],-h[:,1];d=x*np.cos(a)+y*np.sin(a);o[n+' 大']=d.mean()/float(n[1]);o[n+' 向']=(d.sum(1)/np.sqrt((x**2+y**2).sum(1)*721)).mean()
    return o
if __name__=='__main__':
    fs=sorted(glob.glob(D+'*.npy'));V=[]
    for p in fs: a=np.load(p);R=[val(x) for x in a];V.append([[r_[k] for k in R[0]] for r_ in R])
    V=np.array(V);K=list(R[0]);np.savez('data/analysis/silence/val.npz',V=V,K=K,nets=[os.path.basename(p)[:-4] for p in fs],types=TY if TY else []);print(V.shape,K)
