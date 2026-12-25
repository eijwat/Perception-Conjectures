"""一本の線(波長)を二つの軸に畳むと、短い端は長い端と同じ符号になるか。値の合わせこみはしない。
主な決めごとは走らせる前に書いた: 範囲400-700(ほかに4通り)、比べ方の幅は中央の距離の0.25,0.5,1,2倍、距離3通り。
目安(実測): 赤緑の0 = 約475 と 約575 nm、青黄の0 = 約500 nm。"""
import numpy as np, itertools
D=np.genfromtxt('cones2deg.csv',delimiter=',',skip_header=1); D=np.nan_to_num(D)
def cones(lo,hi,step=2,lobe=True):
    w=D[(D[:,0]>=lo)&(D[:,0]<=hi)][::step]; nm=w[:,0]; C=w[:,1:4].copy()
    if not lobe:   # Lの短波長の盛り上がりを消す: L/M比が最小の所(<520)より短い側は、比を最小のまま保つ
        r=C[:,0]/C[:,1]; s=nm<520; k=np.argmin(np.where(s,r,9)); C[:k,0]=r[k]*C[:k,1]
    return nm,C
def zeros(nm,v):
    s=np.sign(v); k=np.where(s[:-1]*s[1:]<0)[0]
    return [int(round(nm[i]+(nm[i+1]-nm[i])*abs(v[i])/(abs(v[i])+abs(v[i+1])))) for i in k]
def mds(d2,k=3):
    n=len(d2);J=np.eye(n)-1/n;B=-.5*J@d2@J;w,V=np.linalg.eigh(B);o=np.argsort(-w)
    return w[o],V[:,o[:k]]
def show(nm,v):
    v=v*np.sign(v[-1] if abs(v[-1])>1e-9 else 1); z=zeros(nm,v)
    return f"0={z} 端同符号={'はい' if v[0]*v[-1]>0 else 'いいえ'} 短端/長端={v[0]/v[-1]:.2f}"
def rep(C,kind):
    if kind=='色度':   # 明るさを除いた L/(L+M), S/(L+M)。Sは最大1にそろえる
        a=np.c_[C[:,0]/(C[:,0]+C[:,1]),C[:,2]/(C[:,0]+C[:,1])]; return (a-a.mean(0))/a.std(0)
    if kind=='割合': return C/C.sum(1,keepdims=True)
    if kind=='対数': return np.log(C+1e-3)
if __name__=='__main__':
    nm,C=cones(390,730,1); r=C[:,0]/(C[:,0]+C[:,1]); k=np.argmin(np.where(nm<520,r,9))
    print('L/(L+M) の短波長側の最小:',nm[k],' 値',[(int(x),round(float(r[nm==x][0]),3)) for x in (400,420,440,460,480,500,550,600,650)])
    print('\n■A Buchsbaum & Gottschalk と同じ考え: ∫CiCj の固有ベクトル(真ん中を引かない)')
    for lobe in (True,False):
        for norm in ('最大1','面積1'):
            nm,C=cones(400,700,1,lobe); C=C/(C.max(0) if norm=='最大1' else C.sum(0))
            w,V=np.linalg.eigh(C.T@C);o=np.argsort(-w)
            for j in (1,2): 
                v=V[:,o[j]]; print(' 盛り上がり',lobe,norm,f'軸{j+1}',np.round(v,2),f'分散{w[o[j]]/w.sum():.3f}',show(nm,C@v))
    print('\n■B 錐体なし。ただの線を、幅つきの似かたで二軸に畳む')
    for lo,hi in ((380,700),(400,700),(420,680),(400,660),(430,730)):
        nm=np.arange(lo,hi+1,2.);d=abs(nm[:,None]-nm)/(hi-lo)
        for s in (.1,.3,1):
            w,V=mds(2-2*np.exp(-d/s)); print(f' {lo}-{hi} 幅{s}: 軸1 {zeros(nm,V[:,0])} 軸2',show(nm,V[:,1]))
    print('\n■C 錐体の値から距離 → 飽和する似かた exp(-(d/s)^2) → 二軸')
    for kind in ('色度','割合','対数'):
        for lobe in (True,False):
            for sf in (.25,.5,1,2,None):
                nm,C=cones(400,700,2,lobe);X=rep(C,kind);d=np.linalg.norm(X[:,None]-X[None],axis=2);m=np.median(d[d>0])
                w,V=mds(d**2 if sf is None else 2-2*np.exp(-(d/(sf*m))**2)); p=w[w>0]
                print(f' {kind} 盛り上がり{lobe} 幅{sf}: 軸1 {show(nm,V[:,0])} | 軸2 {show(nm,V[:,1])} | 二軸で{p[:2].sum()/p.sum():.2f}')
    print('\n■D 端の決め方をずらす(色度、幅0.5と1)')
    for lo,hi in ((390,700),(420,680),(400,660),(430,700),(400,730)):
        for sf in (.5,1):
            nm,C=cones(lo,hi,2);X=rep(C,'色度');d=np.linalg.norm(X[:,None]-X[None],axis=2);m=np.median(d[d>0])
            w,V=mds(2-2*np.exp(-(d/(sf*m))**2)); print(f' {lo}-{hi} 幅{sf}: 軸1 {show(nm,V[:,0])} | 軸2 {show(nm,V[:,1])}')
